from __future__ import annotations

import ast as py_ast
import re
from pathlib import Path
from typing import Any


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
