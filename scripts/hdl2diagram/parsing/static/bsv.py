from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .common import split_top_level, strip_comments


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
