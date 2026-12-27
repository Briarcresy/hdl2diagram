from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .common import delimited, find_matching_delim, safe_eval_int, split_top_level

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
    return re.sub(r'"(?:[^"]|"")*"|--[^\n]*', " ", text)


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
    # 以设计单元为边界，避免 end generate/process/function 或裸 end; 截断架构。
    arch_re = re.compile(
        r"\barchitecture\s+\w+\s+of\s+(\w+)\s+is\b(.*?)"
        r"(?=\b(?:architecture\s+\w+\s+of|entity\s+\w+\s+is|package\s+(?:body\s+)?\w+\s+is)\b|\Z)",
        re.I | re.S,
    )
    inst_re = re.compile(
        r"(\w+)\s*:\s*(?:entity\s+(?:\w+\.)?|component\s+)?(\w+)\s*"
        r"(?:\(\w+\)\s*)?(?=(?:generic|port)\s+map\s*\()",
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
            pos = im.end()
            generic = re.compile(r"generic\s+map\s*", re.I).match(abody, pos)
            if generic:
                params = delimited(abody, generic.end(), "(")
                if not params:
                    continue
                pos = params[1]
            port = re.compile(r"port\s+map\s*\(", re.I).match(abody, pos)
            if not port:
                continue
            p_open = port.end() - 1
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
