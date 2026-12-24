"""多 HDL 静态结构线索，仅供展示模式参考。"""

from __future__ import annotations

import ast as py_ast
import os
import re
from collections import defaultdict
from pathlib import Path
from typing import Any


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

TEST_DIR_NAMES = {"testing", "test", "tests", "tb", "testbench", "sim", "verification"}
TEST_FILE_RE = re.compile(
    r"(?:^test_|_test\.|_tb\.|sim\.scala$|spec\.scala$|golden)", re.I
)


def strip_comments(text: str) -> str:
    """移除 // 和 /* ... */ 注释，保留换行符以便行号对齐。"""

    def _repl(match: re.Match[str]) -> str:
        s = match.group(0)
        if s.startswith('"'):
            return s
        return "\n" * s.count("\n")

    pattern = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*[\s\S]*?\*/')
    return pattern.sub(_repl, text)


def find_matching_delim(text: str, start: int, open_ch: str, close_ch: str) -> int:
    """从 open_ch 位置起找到配对的 close_ch 下标，找不到返回 -1。"""
    depth = 0
    in_str = False
    i = start
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
        elif not in_str:
            if ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    return i
        i += 1
    return -1


def split_top_level(text: str, sep: str = ",") -> list[str]:
    """按顶层分隔符切分，忽略括号内的分隔符。"""
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    in_str = False
    for i, ch in enumerate(text):
        if ch == '"' and (i == 0 or text[i - 1] != "\\"):
            in_str = not in_str
            buf.append(ch)
        elif not in_str:
            if ch in "([{":
                depth += 1
                buf.append(ch)
            elif ch in ")]}":
                depth = max(0, depth - 1)
                buf.append(ch)
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
            else:
                buf.append(ch)
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def safe_eval_int(expr: str, env: dict[str, int]) -> int | None:
    """安全求值简单整数算术表达式（支持 + - * / () 及已知参数名）。"""
    s = expr.strip()
    if not s:
        return None
    if len(s) > 256:
        return None

    def visit(node):
        if isinstance(node, py_ast.Name):
            return env[node.id]
        if isinstance(node, py_ast.Constant) and type(node.value) is int:
            return node.value
        if isinstance(node, py_ast.UnaryOp) and isinstance(node.op, py_ast.USub):
            return -visit(node.operand)
        if isinstance(node, py_ast.BinOp):
            a, b = visit(node.left), visit(node.right)
            if isinstance(node.op, py_ast.Add):
                return a + b
            if isinstance(node.op, py_ast.Sub):
                return a - b
            if isinstance(node.op, py_ast.Mult):
                return a * b
            if isinstance(node.op, py_ast.Div):
                return a // b
        raise ValueError

    try:
        return visit(py_ast.parse(s, mode="eval").body)
    except (SyntaxError, KeyError, ValueError, ArithmeticError, TypeError):
        return None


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


# =============================================================================
# 2. SpinalHDL / Chisel (.scala) 零依赖静态解析器
# =============================================================================


def detect_scala_hdl_lang(text: str) -> str | None:
    if re.search(r"\bimport\s+spinal\.core\b", text):
        return "spinal"
    if re.search(r"\bimport\s+chisel3\b", text):
        return "chisel"
    if (
        re.search(r"\bextends\s+(?:Component|BlackBox)\b", text)
        and "new Bundle" in text
    ):
        return "spinal"
    if re.search(r"\bextends\s+(?:Module|RawModule|MultiIOModule)\b", text):
        return "chisel"
    return None


def estimate_scala_width(type_expr: str, env: dict[str, int]) -> int | None:
    t = type_expr.strip()
    if re.search(r"\bBool\s*\(\s*\)", t):
        return 1
    # SpinalHDL: Bits(16 bits) / UInt(TotalWidth bits) / SInt(W bits)
    m = re.search(r"\b(?:Bits|UInt|SInt)\s*\(\s*([^)]+?)\s+bits\s*\)", t)
    if m:
        return safe_eval_int(m.group(1), env)
    # Chisel: UInt(16.W) / SInt(W.W) / Bits((E + M + 1).W)
    m = re.search(r"\b(?:UInt|SInt|Bits)\s*\(\s*\(?([^)]+?)\)?\.W\s*\)", t)
    if m:
        return safe_eval_int(m.group(1), env)
    return None


def parse_scala_ports(
    body: str, lang: str, env: dict[str, int]
) -> list[dict[str, Any]]:
    ports: list[dict[str, Any]] = []
    seen: set[str] = set()

    # 1. 查找 io = new Bundle { ... } 或 io = IO(new Bundle { ... })
    bundle_re = re.compile(r"\bval\s+io\s*=\s*(?:IO\s*\(\s*)?new\s+Bundle\s*\{")
    for bm in bundle_re.finditer(body):
        brace_open = bm.end() - 1
        brace_close = find_matching_delim(body, brace_open, "{", "}")
        if brace_close == -1:
            continue
        bundle_body = body[brace_open + 1 : brace_close]
        for line in bundle_body.splitlines():
            line_s = line.strip()
            if not line_s.startswith("val "):
                continue
            if lang == "spinal":
                pm = re.match(
                    r"val\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(in|out|master|slave)\s+(.+)",
                    line_s,
                )
                if pm:
                    pname = pm.group(1)
                    raw_dir = pm.group(2)
                    direction = "input" if raw_dir in ("in", "slave") else "output"
                    texpr = pm.group(3)
                    if pname not in seen:
                        seen.add(pname)
                        ports.append(
                            {
                                "name": pname,
                                "direction": direction,
                                "width_bits": estimate_scala_width(texpr, env),
                            }
                        )
            else:
                pm = re.match(
                    r"val\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(Input|Output|Flipped)\s*\((.+)\)",
                    line_s,
                )
                if pm:
                    pname = pm.group(1)
                    raw_dir = pm.group(2)
                    direction = "input" if raw_dir in ("Input", "Flipped") else "output"
                    texpr = pm.group(3)
                    if pname not in seen:
                        seen.add(pname)
                        ports.append(
                            {
                                "name": pname,
                                "direction": direction,
                                "width_bits": estimate_scala_width(texpr, env),
                            }
                        )

    # 2. Chisel 顶层独立 IO(...) 端口: val foo = IO(Input(UInt(32.W)))
    if lang == "chisel":
        for pm in re.finditer(
            r"\bval\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*IO\s*\(\s*(Input|Output|Flipped)\s*\(([^)]+(?:\([^)]*\))?)\)\s*\)",
            body,
        ):
            pname = pm.group(1)
            raw_dir = pm.group(2)
            direction = "input" if raw_dir in ("Input", "Flipped") else "output"
            texpr = pm.group(3)
            if pname not in seen:
                seen.add(pname)
                ports.append(
                    {
                        "name": pname,
                        "direction": direction,
                        "width_bits": estimate_scala_width(texpr, env),
                    }
                )
    return ports


def parse_scala_file(path: Path, rel_path: str) -> list[dict[str, Any]]:
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    text = strip_comments(raw_text)
    lang = detect_scala_hdl_lang(text)
    if not lang:
        return []

    modules: list[dict[str, Any]] = []
    # 匹配 class / case class 定义
    cls_re = re.compile(
        r"\b(?:case\s+)?class\s+([A-Za-z_][A-Za-z0-9_]*)\s*"
        r"(?:\(([^)]*)\))?\s*"
        r"extends\s+([A-Za-z_][A-Za-z0-9_]*)[^{]*\{"
    )

    pos = 0
    while True:
        cm = cls_re.search(text, pos)
        if not cm:
            break
        cname = cm.group(1)
        param_str = cm.group(2) or ""
        base_cls = cm.group(3)
        brace_open = cm.end() - 1
        brace_close = find_matching_delim(text, brace_open, "{", "}")
        if brace_close == -1:
            pos = cm.end()
            continue
        body = text[brace_open + 1 : brace_close]
        pos = brace_close + 1

        # 过滤非硬件类（如纯 Bundle/App/Config）
        if base_cls in ("Bundle", "App", "AnyRef", "Exception"):
            continue

        # 构造参数与局部 val 常量
        param_env: dict[str, int] = {}
        parameters: list[dict[str, Any]] = []
        for raw_p in split_top_level(param_str, ","):
            pm = re.match(
                r"(?:val\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([^=]+?)(?:\s*=\s*(.+))?$",
                raw_p,
            )
            if pm:
                pname = pm.group(1)
                default = pm.group(3).strip() if pm.group(3) else None
                if default:
                    val = safe_eval_int(default, param_env)
                    if val is not None:
                        param_env[pname] = val
                parameters.append({"name": pname, "default": default})

        # 提取局部 val 整数推导（如 val TotalWidth = 1 + ExpoWidth + MantWidth）
        for vm in re.finditer(
            r"\bval\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\n;]+)", body
        ):
            vname, vexpr = vm.group(1), vm.group(2).strip()
            if vname not in param_env:
                val = safe_eval_int(vexpr, param_env)
                if val is not None:
                    param_env[vname] = val

        ports = parse_scala_ports(body, lang, param_env)

        # BlackBox RTL 路径追踪
        bb_rtl = None
        bb_m = re.search(
            r'(?:addRTLPath|addResource|addPath)\s*\(\s*s?"([^"]+)"\s*\)', body
        )
        if bb_m:
            bb_rtl = bb_m.group(1)

        modules.append(
            {
                "name": cname,
                "orig_name": cname,
                "lang": lang,
                "base_class": base_cls,
                "loc": rel_path,
                "parameters": parameters,
                "ports": ports,
                "instances": [],
                "raw_body": body,
                "blackbox_rtl": bb_rtl,
            }
        )
    return modules


def extract_scala_instances_and_edges(
    mod: dict[str, Any], known_modules: set[str]
) -> list[dict[str, Any]]:
    """根据项目内已识别的模块名，从 Scala 模块体中提取子模块例化与生成器倍数。"""
    body = mod["raw_body"]
    self_name = mod["name"]
    instances: list[dict[str, Any]] = []
    seen_insts: set[tuple[str, str]] = set()

    # 匹配 val InstName = ... 块，检查是否包含 List.tabulate / (0 until N).map / Seq.fill / Vec.fill
    # 先按顶层 val 声明拆分
    val_re = re.compile(r"\bval\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*")
    val_matches = list(val_re.finditer(body))

    def _detect_mult(snippet: str) -> str | None:
        m = re.search(r"List\.tabulate\s*\(\s*([^,)]+)\s*,\s*([^)]+)\s*\)", snippet)
        if m:
            return f"{m.group(1).strip()}×{m.group(2).strip()}"
        m = re.search(r"(?:Seq|Vec|Array)\.fill\s*\(\s*([^)]+)\s*\)", snippet)
        if m:
            return m.group(1).strip()
        ranges = re.findall(r"\(\s*0\s+until\s+([^)]+)\s*\)\.map", snippet)
        if ranges:
            return "×".join(r.strip() for r in ranges)
        return None

    for idx, vm in enumerate(val_matches):
        iname = vm.group(1)
        if iname == "io":
            continue
        start = vm.end()
        end = val_matches[idx + 1].start() if idx + 1 < len(val_matches) else len(body)
        # 限制扫描窗口避免跨到无关语句
        snippet = body[start : min(end, start + 600)]
        # 查找已知模块名调用：Module(new Mod(...)) / new Mod(...) / Mod(...)
        for cand in sorted(known_modules, key=len, reverse=True):
            if cand == self_name:
                continue
            if re.search(
                rf"(?:\bnew\s+|\bModule\s*\(\s*new\s+|\b){re.escape(cand)}\s*\(",
                snippet,
            ):
                key = (iname, cand)
                if key not in seen_insts:
                    seen_insts.add(key)
                    mult = _detect_mult(snippet)
                    instances.append(
                        {
                            "instance_name": iname,
                            "module_type": cand,
                            "orig_module_type": cand,
                            "count_hint": mult,
                            "connections": [],
                        }
                    )
                break

    # 额外补充：若 BlackBox 指向了一个已解析的 Verilog 模块（且不同名），建立隐式子实例关联
    bb_rtl = mod.get("blackbox_rtl")
    if bb_rtl:
        bb_stem = Path(bb_rtl).stem
        if bb_stem in known_modules and bb_stem != self_name:
            if not any(i["module_type"] == bb_stem for i in instances):
                instances.append(
                    {
                        "instance_name": f"bb_{bb_stem}",
                        "module_type": bb_stem,
                        "orig_module_type": bb_stem,
                        "count_hint": None,
                        "connections": [],
                    }
                )

    return instances


# =============================================================================
# 2B. VHDL (.vhd / .vhdl) 零依赖静态解析器
# =============================================================================

VHDL_KEYWORDS = {
    "entity",
    "architecture",
    "component",
    "port",
    "generic",
    "map",
    "begin",
    "end",
    "is",
    "of",
    "in",
    "out",
    "inout",
    "buffer",
    "signal",
    "variable",
    "constant",
    "type",
    "subtype",
    "process",
    "if",
    "then",
    "else",
    "elsif",
    "case",
    "when",
    "others",
    "for",
    "loop",
    "generate",
    "with",
    "select",
    "open",
    "null",
    "true",
    "false",
    "downto",
    "to",
    "and",
    "or",
    "not",
    "xor",
}


def strip_vhdl_comments(text: str) -> str:
    return re.sub(r"--[^\n]*", "", text)


def eval_vhdl_type_width(type_expr: str, env: dict[str, int]) -> int | None:
    t = type_expr.strip()
    if (
        re.search(r"\b(?:std_logic|std_ulogic|bit|boolean)\b", t, re.I)
        and "vector" not in t.lower()
    ):
        return 1
    m = re.search(r"\(\s*([^)]+?)\s+(downto|to)\s+([^)]+?)\s*\)", t, re.I)
    if m:
        hi = safe_eval_int(m.group(1), env)
        lo = safe_eval_int(m.group(3), env)
        if hi is not None and lo is not None:
            return abs(hi - lo) + 1
    return None


def parse_vhdl_file(path: Path, rel_path: str) -> list[dict[str, Any]]:
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    text = strip_vhdl_comments(raw_text)
    entities: dict[str, dict[str, Any]] = {}

    # 1. 解析 entity 块
    ent_re = re.compile(
        r"\bentity\s+([A-Za-z_][A-Za-z0-9_]*)\s+is\b([\s\S]*?)\bend\s*(?:entity\b\s*)?\1?\s*;",
        re.I,
    )
    for em in ent_re.finditer(text):
        ename = em.group(1)
        ebody = em.group(2)
        param_env: dict[str, int] = {}
        parameters: list[dict[str, Any]] = []
        ports: list[dict[str, Any]] = []

        # generic (...)
        gm = re.search(r"\bgeneric\s*\(", ebody, re.I)
        if gm:
            g_open = gm.end() - 1
            g_close = find_matching_delim(ebody, g_open, "(", ")")
            if g_close != -1:
                gblock = ebody[g_open + 1 : g_close]
                for item in split_top_level(gblock, ";"):
                    pm = re.match(
                        r"([A-Za-z0-9_,\s]+)\s*:\s*[^:]+?(?::=\s*(.+))?$",
                        item.strip(),
                    )
                    if not pm:
                        continue
                    default = pm.group(2).strip() if pm.group(2) else None
                    for raw_n in pm.group(1).split(","):
                        pname = raw_n.strip()
                        if pname:
                            if default:
                                val = safe_eval_int(default, param_env)
                                if val is not None:
                                    param_env[pname] = val
                            parameters.append({"name": pname, "default": default})

        # port (...)
        pm_head = re.search(r"\bport\s*\(", ebody, re.I)
        if pm_head:
            p_open = pm_head.end() - 1
            p_close = find_matching_delim(ebody, p_open, "(", ")")
            if p_close != -1:
                pblock = ebody[p_open + 1 : p_close]
                for item in split_top_level(pblock, ";"):
                    pm = re.match(
                        r"([A-Za-z0-9_,\s]+)\s*:\s*(in|out|inout|buffer)\s+(.+)$",
                        item.strip(),
                        re.I,
                    )
                    if not pm:
                        continue
                    raw_dir = pm.group(2).lower()
                    direction = (
                        "input"
                        if raw_dir == "in"
                        else ("inout" if raw_dir == "inout" else "output")
                    )
                    width = eval_vhdl_type_width(pm.group(3), param_env)
                    for raw_n in pm.group(1).split(","):
                        pname = raw_n.strip()
                        if pname:
                            ports.append(
                                {
                                    "name": pname,
                                    "direction": direction,
                                    "width_bits": width,
                                }
                            )

        entities[ename.lower()] = {
            "name": ename,
            "orig_name": ename,
            "lang": "vhdl",
            "loc": rel_path,
            "parameters": parameters,
            "ports": ports,
            "instances": [],
            "raw_body": "",
            "blackbox_rtl": None,
        }

    # 2. 解析 architecture 块中的例化（支持 entity work.Foo 与 component Foo）
    arch_re = re.compile(
        r"\barchitecture\s+[A-Za-z_][A-Za-z0-9_]*\s+of\s+([A-Za-z_][A-Za-z0-9_]*)\s+is\b([\s\S]*?)\bend\s+(?:architecture\s+)?[A-Za-z0-9_]*\s*;",
        re.I,
    )
    inst_re = re.compile(
        r"([A-Za-z_][A-Za-z0-9_]*)\s*:\s*(?:entity\s+[A-Za-z_][A-Za-z0-9_]*\.|component\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*(?:\([^)]*\))?\s*(?:generic\s+map\s*\((?:[^()]|\([^()]*\))*\)\s*)?port\s+map\s*\(",
        re.I,
    )
    for am in arch_re.finditer(text):
        ename_l = am.group(1).lower()
        abody = am.group(2)
        mod = entities.get(ename_l)
        if not mod:
            continue
        mod["raw_body"] = abody
        for im in inst_re.finditer(abody):
            iname = im.group(1)
            mtype = im.group(2)
            if iname.lower() in VHDL_KEYWORDS or mtype.lower() in VHDL_KEYWORDS:
                continue
            p_open = im.end() - 1
            p_close = find_matching_delim(abody, p_open, "(", ")")
            if p_close == -1:
                continue
            pmap_str = abody[p_open + 1 : p_close]
            conns: list[dict[str, Any]] = []
            for item in split_top_level(pmap_str, ","):
                if "=>" not in item:
                    continue
                pin, sig_expr = item.split("=>", 1)
                pin_name = re.split(r"[\s(]", pin.strip())[0]
                sigs = [
                    tok
                    for tok in re.findall(r"\b([A-Za-z_][A-Za-z0-9_]*)\b", sig_expr)
                    if tok.lower() not in VHDL_KEYWORDS
                ]
                if pin_name and sigs:
                    conns.append({"pin": pin_name, "signals": sigs})
            # 检测前方是否处于 for ... generate 循环中
            prefix = abody[max(0, im.start() - 160) : im.start()]
            gm = re.search(
                r"\bfor\s+[A-Za-z_][A-Za-z0-9_]*\s+in\s+([^)]+?)\s+generate\b",
                prefix,
                re.I,
            )
            count_hint = gm.group(1).strip() if gm else None
            mod["instances"].append(
                {
                    "instance_name": iname,
                    "module_type": mtype,
                    "orig_module_type": mtype,
                    "count_hint": count_hint,
                    "connections": conns,
                }
            )

    return list(entities.values())


# =============================================================================
# 2C. Python HDL (Amaranth / nMigen / MyHDL) 基于标准库 ast 的静态解析器
# =============================================================================


def is_hdl_python_file(path: Path) -> bool:
    """快速判断 .py 文件是否为 Amaranth / nMigen / MyHDL 硬件描述文件（忽略普通 Python 脚本）。"""
    try:
        head = path.read_text(encoding="utf-8", errors="ignore")[:4000]
    except OSError:
        return False
    return bool(re.search(r"\b(?:import|from)\s+(?:amaranth|nmigen|myhdl)\b", head))


def _py_const_int(node: py_ast.AST | None) -> int | None:
    if isinstance(node, py_ast.Constant) and isinstance(node.value, int):
        return node.value
    return None


def parse_python_hdl_file(path: Path, rel_path: str) -> list[dict[str, Any]]:
    if not is_hdl_python_file(path):
        return []
    src = path.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = py_ast.parse(src, filename=str(path))
    except SyntaxError as exc:
        raise ValueError(f"{rel_path}: {exc}") from exc

    lang = "myhdl" if re.search(r"\bmyhdl\b", src) else "amaranth"
    modules: list[dict[str, Any]] = []

    if lang == "amaranth":
        for node in tree.body:
            if not isinstance(node, py_ast.ClassDef):
                continue
            bases = {
                (b.id if isinstance(b, py_ast.Name) else getattr(b, "attr", ""))
                for b in node.bases
            }
            if not (bases & {"Elaboratable", "Component", "Module"}):
                continue
            parameters: list[dict[str, Any]] = []
            ports: list[dict[str, Any]] = []
            instances: list[dict[str, Any]] = []
            seen_ports: set[str] = set()

            for item in node.body:
                if isinstance(item, py_ast.FunctionDef) and item.name == "__init__":
                    defaults = [None] * (
                        len(item.args.args) - len(item.args.defaults)
                    ) + list(item.args.defaults)
                    for arg, dval in zip(item.args.args, defaults):
                        if arg.arg == "self":
                            continue
                        parameters.append(
                            {
                                "name": arg.arg,
                                "default": py_ast.unparse(dval) if dval else None,
                            }
                        )
                    for sub in py_ast.walk(item):
                        if isinstance(sub, py_ast.Assign) and isinstance(
                            sub.value, py_ast.Call
                        ):
                            fn = sub.value.func
                            fname = (
                                fn.id
                                if isinstance(fn, py_ast.Name)
                                else getattr(fn, "attr", "")
                            )
                            if fname == "Signal":
                                w = (
                                    _py_const_int(sub.value.args[0])
                                    if sub.value.args
                                    else 1
                                )
                                for tgt in sub.targets:
                                    if (
                                        isinstance(tgt, py_ast.Attribute)
                                        and isinstance(tgt.value, py_ast.Name)
                                        and tgt.value.id == "self"
                                    ):
                                        pname = tgt.attr
                                        if pname not in seen_ports:
                                            seen_ports.add(pname)
                                            pdir = "unknown"
                                            ports.append(
                                                {
                                                    "name": pname,
                                                    "direction": pdir,
                                                    "width_bits": w,
                                                }
                                            )
                elif isinstance(item, py_ast.FunctionDef) and item.name == "elaborate":
                    for sub in py_ast.walk(item):
                        if isinstance(sub, py_ast.Assign) and isinstance(
                            sub.value, py_ast.Call
                        ):
                            for tgt in sub.targets:
                                # m.submodules.foo = Bar(...) 或 m.submodules += Bar(...)
                                is_submod = False
                                iname = ""
                                if (
                                    isinstance(tgt, py_ast.Attribute)
                                    and isinstance(tgt.value, py_ast.Attribute)
                                    and tgt.value.attr == "submodules"
                                ):
                                    is_submod = True
                                    iname = tgt.attr
                                elif (
                                    isinstance(tgt, py_ast.Subscript)
                                    and isinstance(tgt.value, py_ast.Attribute)
                                    and tgt.value.attr == "submodules"
                                ):
                                    is_submod = True
                                    iname = py_ast.unparse(tgt.slice)
                                if is_submod:
                                    cfunc = sub.value.func
                                    mtype = (
                                        cfunc.id
                                        if isinstance(cfunc, py_ast.Name)
                                        else getattr(cfunc, "attr", "")
                                    )
                                    if mtype:
                                        instances.append(
                                            {
                                                "instance_name": iname or mtype.lower(),
                                                "module_type": mtype,
                                                "orig_module_type": mtype,
                                                "count_hint": None,
                                                "connections": [],
                                            }
                                        )
            modules.append(
                {
                    "name": node.name,
                    "orig_name": node.name,
                    "lang": "amaranth",
                    "loc": rel_path,
                    "parameters": parameters,
                    "ports": ports,
                    "instances": instances,
                    "raw_body": src,
                    "blackbox_rtl": None,
                }
            )
    else:
        # MyHDL: @block def Foo(a, b, out): ...
        for node in tree.body:
            if not isinstance(node, py_ast.FunctionDef):
                continue
            decs = {
                (d.id if isinstance(d, py_ast.Name) else getattr(d, "attr", ""))
                for d in node.decorator_list
            }
            if "block" not in decs:
                continue
            ports = [
                {
                    "name": a.arg,
                    "direction": "unknown",
                    "width_bits": None,
                }
                for a in node.args.args
            ]
            modules.append(
                {
                    "name": node.name,
                    "orig_name": node.name,
                    "lang": "myhdl",
                    "loc": rel_path,
                    "parameters": [],
                    "ports": ports,
                    "instances": [],
                    "raw_body": py_ast.unparse(node),
                    "blackbox_rtl": None,
                }
            )
    return modules


# =============================================================================
# 2D. Bluespec SystemVerilog (.bsv) 零依赖静态解析器
# =============================================================================


def parse_bsv_file(path: Path, rel_path: str) -> list[dict[str, Any]]:
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    text = strip_comments(raw_text)
    modules: list[dict[str, Any]] = []

    # 解析 interface 方法作为端口线索
    ifcs: dict[str, list[dict[str, Any]]] = {}
    ifc_re = re.compile(
        r"\binterface\s+([A-Za-z_][A-Za-z0-9_]*)\b[^;]*;([\s\S]*?)\bendinterface\b"
    )
    for im in ifc_re.finditer(text):
        iname, ibody = im.group(1), im.group(2)
        mports: list[dict[str, Any]] = []
        for mm in re.finditer(r"\bmethod\s+([^\n;]+);", ibody):
            decl = mm.group(1).strip()
            nm = re.search(r"([A-Za-z_][A-Za-z0-9_]*)\s*(?:\(|$)", decl)
            if nm:
                pdir = (
                    "input"
                    if decl.startswith("Action") and not decl.startswith("ActionValue")
                    else "output"
                )
                wm = re.search(r"Bit#\s*\(\s*(\d+)\s*\)", decl)
                mports.append(
                    {
                        "name": nm.group(1),
                        "direction": pdir,
                        "width_bits": int(wm.group(1)) if wm else None,
                    }
                )
        ifcs[iname] = mports

    mod_re = re.compile(
        r"\bmodule\s+([A-Za-z_][A-Za-z0-9_]*)\s*(?:#\s*\(([^)]*)\))?\s*\(([^)]*)\)\s*;([\s\S]*?)\bendmodule\b"
    )
    for mm in mod_re.finditer(text):
        mname = mm.group(1)
        param_str = mm.group(2) or ""
        ifc_str = mm.group(3).strip()
        mbody = mm.group(4)

        parameters = [
            {"name": p.strip().split()[-1], "default": None}
            for p in split_top_level(param_str, ",")
            if p.strip()
        ]
        ifc_name = ifc_str.split("#")[0].split()[-1] if ifc_str else ""
        ports = list(ifcs.get(ifc_name, []))

        instances: list[dict[str, Any]] = []
        # 匹配 `Type inst <- mkSub(...);` 或 `let inst <- replicateM(N, mkSub);`
        for inst_m in re.finditer(
            r"(?:[A-Za-z_][A-Za-z0-9_#<>(),\s]*?)\b([A-Za-z_][A-Za-z0-9_]*)\s*<-\s*([^\n;]+);",
            mbody,
        ):
            iname = inst_m.group(1)
            rhs = inst_m.group(2).strip()
            rep = re.search(
                r"replicateM\s*\(\s*([^,]+)\s*,\s*([A-Za-z_][A-Za-z0-9_]*)", rhs
            )
            if rep:
                instances.append(
                    {
                        "instance_name": iname,
                        "module_type": rep.group(2),
                        "orig_module_type": rep.group(2),
                        "count_hint": rep.group(1).strip(),
                        "connections": [],
                    }
                )
            else:
                cm = re.match(r"([A-Za-z_][A-Za-z0-9_]*)", rhs)
                if cm and cm.group(1) not in (
                    "mkReg",
                    "mkRegU",
                    "mkDWire",
                    "mkWire",
                    "mkPulseWire",
                ):
                    instances.append(
                        {
                            "instance_name": iname,
                            "module_type": cm.group(1),
                            "orig_module_type": cm.group(1),
                            "count_hint": None,
                            "connections": [],
                        }
                    )

        modules.append(
            {
                "name": mname,
                "orig_name": mname,
                "lang": "bsv",
                "loc": rel_path,
                "parameters": parameters,
                "ports": ports,
                "instances": instances,
                "raw_body": mbody,
                "blackbox_rtl": None,
            }
        )
    return modules


# =============================================================================
# 3. 作用域连接推导与 IR 汇总
# =============================================================================


def derive_fallback_scope(
    mod: dict[str, Any], modules_by_name: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    edges: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str, str, str]] = set()
    port_map = {p["name"]: p for p in mod["ports"]}
    inst_map = {inst["instance_name"]: inst for inst in mod["instances"]}

    def _add_edge(
        src_kind,
        src_inst,
        src_mod,
        dst_kind,
        dst_inst,
        dst_mod,
        net,
        width=None,
        direction="directed",
    ):
        key = (src_inst, dst_inst, net, direction)
        if key in seen_edges or src_inst == dst_inst:
            return
        seen_edges.add(key)
        edges.append(
            {
                "from": {"kind": src_kind, "instance": src_inst, "module": src_mod},
                "to": {"kind": dst_kind, "instance": dst_inst, "module": dst_mod},
                "direction": direction,
                "net": net,
                "width_bits": width,
            }
        )

    if mod["lang"] in ("verilog", "vhdl"):
        # 按共享线网将 boundary 和各子实例关联起来
        net_users: dict[str, list[tuple[str, str, str, str]]] = defaultdict(list)
        for pname, pinfo in port_map.items():
            net_users[pname].append(
                ("boundary", "boundary", mod["name"], pinfo["direction"])
            )
        for inst in mod["instances"]:
            child = modules_by_name.get(inst["module_type"])
            child_ports = (
                {p["name"]: p["direction"] for p in child["ports"]} if child else {}
            )
            for conn in inst.get("connections", []):
                pdir = child_ports.get(conn["pin"], "unknown")
                for sig in conn["signals"]:
                    net_users[sig].append(
                        ("instance", inst["instance_name"], inst["module_type"], pdir)
                    )
        for net, users in net_users.items():
            if len(users) < 2:
                continue
            width = port_map[net]["width_bits"] if net in port_map else None
            drivers = [
                u
                for u in users
                if (u[0] == "boundary" and u[3] == "input")
                or (u[0] == "instance" and u[3] == "output")
            ]
            sinks = [
                u
                for u in users
                if (u[0] == "boundary" and u[3] == "output")
                or (u[0] == "instance" and u[3] == "input")
            ]
            if drivers and sinks:
                for d in drivers:
                    for s in sinks:
                        _add_edge(
                            d[0], d[1], d[2], s[0], s[1], s[2], net, width, "directed"
                        )
            else:
                # 方向未知时以第一项为中心连无向/双向边
                u0 = users[0]
                for u1 in users[1:]:
                    _add_edge(
                        u0[0],
                        u0[1],
                        u0[2],
                        u1[0],
                        u1[1],
                        u1[2],
                        net,
                        width,
                        "undirected",
                    )
    else:
        # SpinalHDL / Chisel: 解析 `lhs := rhs` 与 `a <> b`
        body = mod["raw_body"]
        # 构造实例名匹配正则
        if inst_map:
            inst_names_alt = "|".join(
                re.escape(k) for k in sorted(inst_map, key=len, reverse=True)
            )
            # 识别形如 Foo(i)(j).io.bar 或 Foo.io.bar 或 io.bar
            ref_re = re.compile(
                rf"\b(io|{inst_names_alt})(?:\s*\([^)]*\))*\s*(?:\.io)?\.([A-Za-z_][A-Za-z0-9_]*)"
            )
            for line in body.splitlines():
                op = None
                if ":=" in line:
                    op = ":="
                elif "<>" in line:
                    op = "<>"
                if not op:
                    continue
                lhs, rhs = line.split(op, 1)
                lhs_refs = ref_re.findall(lhs)
                rhs_refs = ref_re.findall(rhs)
                if not lhs_refs or not rhs_refs:
                    continue
                l_obj, l_sig = lhs_refs[0]
                for r_obj, r_sig in rhs_refs:
                    if l_obj == r_obj:
                        continue
                    src_kind = "boundary" if r_obj == "io" else "instance"
                    src_mod = (
                        mod["name"] if r_obj == "io" else inst_map[r_obj]["module_type"]
                    )
                    src_inst = "boundary" if r_obj == "io" else r_obj
                    dst_kind = "boundary" if l_obj == "io" else "instance"
                    dst_mod = (
                        mod["name"] if l_obj == "io" else inst_map[l_obj]["module_type"]
                    )
                    dst_inst = "boundary" if l_obj == "io" else l_obj
                    net_name = r_sig if r_obj == "io" else l_sig
                    width = (
                        port_map[net_name]["width_bits"]
                        if net_name in port_map
                        else None
                    )
                    direction = "undirected" if op == "<>" else "directed"
                    _add_edge(
                        src_kind,
                        src_inst,
                        src_mod,
                        dst_kind,
                        dst_inst,
                        dst_mod,
                        net_name,
                        width,
                        direction,
                    )

    return {"edges": edges}


def build_ir_fallback(
    files: list[Path],
    top_override: str | None = None,
    extra_warnings: list[str] | None = None,
) -> dict[str, Any]:
    warnings: list[str] = list(extra_warnings or [])
    if len(files) == 1:
        root = files[0].parent
    else:
        root = Path(os.path.commonpath([str(f) for f in files]))

    parsed_modules: list[dict[str, Any]] = []
    skipped_tests: list[str] = []
    langs_seen: set[str] = set()

    # 若传入多个文件（通常来自目录扫描），自动过滤明显的测试台文件
    filter_tests = len(files) > 1
    for f in files:
        rel = f.relative_to(root).as_posix()
        parts_lower = {p.lower() for p in f.relative_to(root).parts[:-1]}
        if filter_tests and (
            parts_lower & TEST_DIR_NAMES or TEST_FILE_RE.search(f.name)
        ):
            skipped_tests.append(rel)
            continue
        ext = f.suffix.lower()
        if ext in (".v", ".sv"):
            mods = parse_verilog_file(f, rel)
            if mods:
                langs_seen.add("verilog")
                parsed_modules.extend(mods)
        elif ext == ".scala":
            mods = parse_scala_file(f, rel)
            for m in mods:
                langs_seen.add(m["lang"])
            parsed_modules.extend(mods)
        elif ext in (".vhd", ".vhdl"):
            mods = parse_vhdl_file(f, rel)
            if mods:
                langs_seen.add("vhdl")
                parsed_modules.extend(mods)
        elif ext == ".py":
            mods = parse_python_hdl_file(f, rel)
            for m in mods:
                langs_seen.add(m["lang"])
            parsed_modules.extend(mods)
        elif ext == ".bsv":
            mods = parse_bsv_file(f, rel)
            if mods:
                langs_seen.add("bsv")
                parsed_modules.extend(mods)

    if skipped_tests:
        warnings.append(
            f"已自动跳过 {len(skipped_tests)} 个测试/仿真文件（如需解析请直接指定单文件）"
        )

    if not parsed_modules:
        raise ValueError(
            "未能从输入文件中解析出任何 Verilog/SV/SpinalHDL/Chisel/VHDL/Amaranth/MyHDL/BSV 模块。"
        )

    modules_by_name: dict[str, dict[str, Any]] = {}
    for m in parsed_modules:
        # 若 SpinalHDL BlackBox 与底层 Verilog 模块同名，合并保留 Verilog 内部结构同时标注黑盒桥接
        if m["name"] in modules_by_name:
            warnings.append(f"存在同名定义 {m['name']}，请核实来源和实际配置")
            existing = modules_by_name[m["name"]]
            if existing["lang"] == "verilog" and m["lang"] != "verilog":
                continue
            if m["lang"] == "verilog" and existing["lang"] != "verilog":
                modules_by_name[m["name"]] = m
                continue
        modules_by_name[m["name"]] = m

    known_names = set(modules_by_name.keys())

    # 第二遍：提取 Scala 模块的子实例（此时已知所有 Scala + Verilog 模块名）
    for m in modules_by_name.values():
        if m["lang"] in ("spinal", "chisel"):
            m["instances"] = extract_scala_instances_and_edges(m, known_names)

    # 推导顶层模块
    referenced: set[str] = set()
    for m in modules_by_name.values():
        for inst in m["instances"]:
            referenced.add(inst["module_type"])

    unreferenced = [name for name in modules_by_name if name not in referenced]
    # 优先选有子模块的未引用模块作为顶层候选
    top_candidates = [
        n for n in unreferenced if modules_by_name[n]["instances"]
    ] or unreferenced

    if top_override:
        if top_override not in modules_by_name:
            raise ValueError(
                f"指定的顶层模块 '{top_override}' 不存在于解析结果中。可用模块：{sorted(modules_by_name)}"
            )
        top_module = top_override
    else:
        if len(top_candidates) == 1:
            top_module = top_candidates[0]
        elif len(top_candidates) > 1:
            # 选择子模块最多、端口最丰富的模块作为默认顶层，并给出提示警告
            top_candidates.sort(
                key=lambda n: (
                    len(modules_by_name[n]["instances"]),
                    len(modules_by_name[n]["ports"]),
                ),
                reverse=True,
            )
            top_module = top_candidates[0]
            warnings.append(
                f"检测到多个候选顶层模块 {top_candidates}，默认选中 '{top_module}'（可用 --top 显式指定）"
            )
        else:
            top_module = next(iter(modules_by_name.keys()))

    # 生成作用域连接
    scopes: dict[str, dict[str, Any]] = {}
    for m_name, m_data in modules_by_name.items():
        if m_name == top_module or m_data["instances"]:
            scopes[m_name] = derive_fallback_scope(m_data, modules_by_name)

    clean_modules = {
        k: {
            "name": v["name"],
            "orig_name": v["orig_name"],
            "lang": v["lang"],
            "level": 0 if k == top_module else 1,
            "loc": v["loc"],
            "parameters": v["parameters"],
            "ports": v["ports"],
            "instances": [
                {
                    "instance_name": i["instance_name"],
                    "module_type": i["module_type"],
                    "orig_module_type": i["orig_module_type"],
                    **({"count_hint": i["count_hint"]} if i.get("count_hint") else {}),
                }
                for i in v["instances"]
            ],
        }
        for k, v in modules_by_name.items()
    }

    frontend_desc = "python-fallback (" + "+".join(sorted(langs_seen)) + ")"
    ir_raw: dict[str, Any] = {
        "schema_version": "2.0",
        "parser": {
            "frontend": frontend_desc,
            "version": "1.0",
        },
        "source_files": [f.relative_to(root).as_posix() for f in files],
        "top_module": top_module,
        "modules": clean_modules,
        "scopes": scopes,
        "parse_warnings": warnings,
    }
    return ir_raw
