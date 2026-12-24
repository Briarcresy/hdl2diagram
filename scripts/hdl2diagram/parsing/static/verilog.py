from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .common import find_matching_delim, safe_eval_int, strip_comments

VERILOG_KEYWORDS = {
    "module",
    "endmodule",
    "input",
    "output",
    "inout",
    "wire",
    "reg",
    "logic",
    "bit",
    "byte",
    "shortint",
    "int",
    "longint",
    "integer",
    "real",
    "time",
    "parameter",
    "localparam",
    "assign",
    "always",
    "always_ff",
    "always_comb",
    "always_latch",
    "initial",
    "final",
    "begin",
    "end",
    "if",
    "else",
    "for",
    "while",
    "repeat",
    "forever",
    "case",
    "casex",
    "casez",
    "endcase",
    "default",
    "generate",
    "endgenerate",
    "genvar",
    "function",
    "endfunction",
    "task",
    "endtask",
    "typedef",
    "struct",
    "union",
    "enum",
    "import",
    "export",
    "package",
    "endpackage",
    "interface",
    "endinterface",
    "modport",
    "clocking",
    "endclocking",
    "property",
    "endproperty",
    "sequence",
    "endsequence",
    "assert",
    "assume",
    "cover",
    "return",
    "void",
    "signed",
    "unsigned",
    "tri",
    "supply0",
    "supply1",
    "wand",
    "wor",
    "uwire",
    "string",
    "chandle",
    "event",
    "buf",
    "not",
    "and",
    "nand",
    "or",
    "nor",
    "xor",
    "xnor",
    "bufif0",
    "bufif1",
    "notif0",
    "notif1",
    "pullup",
    "pulldown",
    "tran",
    "specify",
    "endspecify",
    "primitive",
    "endprimitive",
    "table",
    "endtable",
    "disable",
    "fork",
    "join",
    "join_any",
    "join_none",
    "wait",
    "force",
    "release",
    "deassign",
    "defparam",
    "unique",
    "priority",
    "automatic",
    "static",
    "const",
    "var",
    "ref",
    "packed",
    "tagged",
    "virtual",
    "class",
    "endclass",
    "extends",
    "implements",
    "new",
    "this",
    "super",
    "null",
    "posedge",
    "negedge",
    "edge",
}


def eval_verilog_range(range_expr: str | None, env: dict[str, int]) -> int | None:
    if not range_expr:
        return 1
    m = re.match(r"^\s*\[([^:\]]+):([^\]]+)\]\s*$", range_expr)
    if not m:
        return None
    hi = safe_eval_int(m.group(1), env)
    lo = safe_eval_int(m.group(2), env)
    if hi is not None and lo is not None:
        return abs(hi - lo) + 1
    return None


# =============================================================================
# 1. Verilog / SystemVerilog 零依赖降级解析器
# =============================================================================


def parse_verilog_file(path: Path, rel_path: str) -> list[dict[str, Any]]:
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    text = strip_comments(raw_text)
    modules: list[dict[str, Any]] = []

    mod_re = re.compile(r"\bmodule\s+([A-Za-z_][A-Za-z0-9_$]*)\b")
    pos = 0
    while True:
        m = mod_re.search(text, pos)
        if not m:
            break
        m_name = m.group(1)
        end_m = re.search(r"\bendmodule\b", text[m.end() :])
        if not end_m:
            break
        body_end = m.end() + end_m.start()
        mod_chunk = text[m.end() : body_end]
        pos = m.end() + end_m.end()

        # 解析头部参数与端口列表
        idx = 0
        n = len(mod_chunk)
        while idx < n and mod_chunk[idx].isspace():
            idx += 1

        param_env: dict[str, int] = {}
        parameters: list[dict[str, Any]] = []

        if idx < n and mod_chunk[idx] == "#":
            p_open = mod_chunk.find("(", idx)
            if p_open != -1:
                p_close = find_matching_delim(mod_chunk, p_open, "(", ")")
                if p_close != -1:
                    param_block = mod_chunk[p_open + 1 : p_close]
                    for pm in re.finditer(
                        r"\b(?:parameter|localparam)\b[^=,;]*?\b([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^,;]+)",
                        param_block,
                    ):
                        pname = pm.group(1)
                        pval_str = pm.group(2).strip()
                        val = safe_eval_int(pval_str, param_env)
                        if val is not None:
                            param_env[pname] = val
                        parameters.append({"name": pname, "default": pval_str})
                    idx = p_close + 1

        while idx < n and mod_chunk[idx].isspace():
            idx += 1

        port_header = ""
        if idx < n and mod_chunk[idx] == "(":
            p_close = find_matching_delim(mod_chunk, idx, "(", ")")
            if p_close != -1:
                port_header = mod_chunk[idx + 1 : p_close]
                idx = p_close + 1

        semi = mod_chunk.find(";", idx)
        body = mod_chunk[semi + 1 :] if semi != -1 else mod_chunk[idx:]

        # 模块体内的 parameter / localparam
        for pm in re.finditer(
            r"\b(?:parameter|localparam)\b[^=;]*?\b([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^;]+);",
            body,
        ):
            pname = pm.group(1)
            pval_str = pm.group(2).strip()
            val = safe_eval_int(pval_str, param_env)
            if val is not None:
                param_env[pname] = val
            if not any(p["name"] == pname for p in parameters):
                parameters.append({"name": pname, "default": pval_str})

        # 端口解析（支持 ANSI 头部与非 ANSI 体部声明）
        ports: list[dict[str, Any]] = []
        seen_ports: set[str] = set()
        port_decl_re = re.compile(
            r"\b(input|output|inout)\b"
            r"(?:\s+(?:wire|reg|logic|signed|unsigned))*"
            r"\s*(\[[^\]]+\])?"
            r"\s*([A-Za-z_][A-Za-z0-9_,\s]*)"
        )

        def _collect_ports(src_str: str) -> None:
            for item in re.split(r"[;,]", src_str):
                pm = port_decl_re.search(item)
                if not pm:
                    continue
                direction = pm.group(1)
                width = eval_verilog_range(pm.group(2), param_env)
                names_part = pm.group(3)
                for raw_name in names_part.split(","):
                    pname = raw_name.strip().split("=")[0].strip()
                    if (
                        pname
                        and re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", pname)
                        and pname not in VERILOG_KEYWORDS
                        and pname not in seen_ports
                    ):
                        seen_ports.add(pname)
                        ports.append(
                            {
                                "name": pname,
                                "direction": direction,
                                "width_bits": width,
                            }
                        )

        _collect_ports(port_header)
        _collect_ports(body)

        # 子模块例化解析
        instances: list[dict[str, Any]] = []
        inst_re = re.compile(
            r"(?:^|[;\n])\s*([A-Za-z_][A-Za-z0-9_]*)\s*(?:#\s*\((?:[^()]|\([^()]*\))*\)\s*)?"
            r"([A-Za-z_][A-Za-z0-9_]*)\s*\(",
            re.M,
        )
        for im in inst_re.finditer(body):
            mtype = im.group(1)
            iname = im.group(2)
            if mtype.lower() in VERILOG_KEYWORDS or iname.lower() in VERILOG_KEYWORDS:
                continue
            paren_start = im.end() - 1
            paren_end = find_matching_delim(body, paren_start, "(", ")")
            if paren_end == -1:
                continue
            conn_str = body[paren_start + 1 : paren_end]
            # 确认后面紧跟分号
            after = body[paren_end + 1 :].lstrip()
            if not after.startswith(";"):
                continue
            conns: list[dict[str, Any]] = []
            for cm in re.finditer(
                r"\.([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)", conn_str
            ):
                pin_name = cm.group(1)
                expr = cm.group(2).strip()
                sigs = [
                    tok
                    for tok in re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\b", expr)
                    if tok.lower() not in VERILOG_KEYWORDS
                ]
                conns.append({"pin": pin_name, "signals": sigs})
            instances.append(
                {
                    "instance_name": iname,
                    "module_type": mtype,
                    "orig_module_type": mtype,
                    "count_hint": None,
                    "connections": conns,
                }
            )

        modules.append(
            {
                "name": m_name,
                "orig_name": m_name,
                "lang": "verilog",
                "loc": rel_path,
                "parameters": parameters,
                "ports": ports,
                "instances": instances,
                "raw_body": body,
                "blackbox_rtl": None,
            }
        )
    return modules
