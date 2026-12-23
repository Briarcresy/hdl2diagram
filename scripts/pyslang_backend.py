#!/usr/bin/env python3
"""基于 pyslang (Slang SystemVerilog Compiler) 的跨平台高精度 Verilog/SV 解析后端。

支持 Windows / macOS / Linux 原生运行（pip install pyslang，无需 Verilator/WSL），
输出与 parse_verilog.py 完全一致的 ir_raw 字典结构。
"""

from __future__ import annotations

import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path
from typing import Any


def is_pyslang_available() -> bool:
    try:
        import pyslang  # noqa: F401
        return True
    except ImportError:
        return False


def _norm_dir(direction: Any) -> str:
    s = str(direction).lower()
    if "inout" in s:
        return "inout"
    if "out" in s:
        return "output"
    if "in" in s:
        return "input"
    return "unknown"


def _bit_width(sym: Any) -> int | None:
    try:
        t = getattr(sym, "type", None)
        if t is None and hasattr(sym, "internalSymbol") and sym.internalSymbol is not None:
            t = getattr(sym.internalSymbol, "type", None)
        if t is not None:
            w = getattr(t, "bitWidth", None)
            if isinstance(w, int) and w > 0:
                return w
    except Exception:
        pass
    return None


def _collect_expr_names(expr: Any, out: set[str]) -> None:
    """递归提取 pyslang Expression 中引用的信号/变量名。"""
    if expr is None:
        return
    sym = getattr(expr, "symbol", None)
    if sym is not None:
        name = getattr(sym, "name", "")
        if name:
            out.add(name)
            return
    # 常见子表达式属性：left/right (Assignment/Binary), operand (Conversion/Unary), value (ElementSelect/RangeSelect), operands (Concatenation)
    for attr in ("left", "right", "operand", "value", "expr"):
        child = getattr(expr, attr, None)
        if child is not None and child is not expr:
            _collect_expr_names(child, out)
    operands = getattr(expr, "operands", None)
    if operands is not None:
        try:
            for op in operands:
                _collect_expr_names(op, out)
        except TypeError:
            pass


def _iter_body_members(scope: Any, ast_mod: Any):
    """递归展开 GenerateBlock / GenerateBlockArray / InstanceArray，遍历所有直接与生成体成员。"""
    for member in scope:
        kind = member.kind
        if kind in (
            ast_mod.SymbolKind.GenerateBlock,
            ast_mod.SymbolKind.GenerateBlockArray,
            ast_mod.SymbolKind.InstanceArray,
        ):
            # 仅展开已激活的 generate 分支
            if hasattr(member, "isUninstantiated") and member.isUninstantiated:
                continue
            yield from _iter_body_members(member, ast_mod)
        else:
            yield member


def _compute_digest(payload: dict[str, Any]) -> str:
    structure = {
        key: payload[key]
        for key in ("schema_version", "top_module", "modules", "scopes")
    }
    blob = json.dumps(
        structure, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(blob).hexdigest()


def build_ir_pyslang(
    files: list[Path],
    top_override: str | None = None,
    incdirs=(),
    defines=(),
) -> dict[str, Any]:
    import pyslang
    from pyslang import ast, syntax

    sm = pyslang.SourceManager()
    for d in incdirs:
        try:
            sm.addUserDirectories(str(d))
        except Exception:
            pass

    bag = pyslang.Bag()
    if defines:
        try:
            pp_opts = pyslang.parsing.PreprocessorOptions()
            pp_opts.predefines = list(defines)
            bag.preprocessorOptions = pp_opts
        except Exception:
            pass

    if top_override:
        comp_opts = ast.CompilationOptions()
        comp_opts.topModules = {top_override}
        bag.compilationOptions = comp_opts

    comp = ast.Compilation(bag)
    warnings: list[str] = []

    for f in files:
        try:
            tree = syntax.SyntaxTree.fromFile(str(f), sm, bag)
            comp.addSyntaxTree(tree)
        except Exception as exc:
            warnings.append(f"pyslang 读取失败 {f.name}: {exc}")

    root = comp.getRoot()
    top_instances = list(root.topInstances)
    if not top_instances:
        raise RuntimeError("pyslang 未在输入文件中找到任何顶层模块。")

    if top_override:
        matched = [t for t in top_instances if t.definition.name == top_override or t.name == top_override]
        if not matched:
            avail = [t.definition.name for t in top_instances]
            raise ValueError(f"指定的顶层模块 '{top_override}' 不存在，候选顶层：{avail}")
        primary_top = matched[0]
    else:
        if len(top_instances) > 1:
            names = [t.definition.name for t in top_instances]
            warnings.append(
                f"检测到多个候选顶层模块 {names}，默认选中 '{names[0]}'（可用 --top 显式指定）"
            )
        primary_top = top_instances[0]

    modules_by_name: dict[str, dict[str, Any]] = {}
    scopes: dict[str, dict[str, Any]] = {}
    visited_defs: set[str] = set()

    def _visit_instance(inst_sym: Any, level: int) -> None:
        def_name = inst_sym.definition.name
        if def_name in visited_defs:
            return
        visited_defs.add(def_name)

        body = inst_sym.body
        parameters: list[dict[str, Any]] = []
        ports: list[dict[str, Any]] = []
        port_map: dict[str, dict[str, Any]] = {}

        for p in body.portList:
            pdir = _norm_dir(getattr(p, "direction", "unknown"))
            pw = _bit_width(p)
            pinfo = {"name": p.name, "direction": pdir, "width_bits": pw}
            ports.append(pinfo)
            port_map[p.name] = pinfo

        instances: list[dict[str, Any]] = []
        net_users: dict[str, list[tuple[str, str, str, str, int | None]]] = defaultdict(list)

        for pname, pinfo in port_map.items():
            net_users[pname].append(("boundary", "boundary", def_name, pinfo["direction"], pinfo["width_bits"]))

        seen_params: set[str] = set()
        for member in body:
            if member.kind == ast.SymbolKind.Parameter and member.name not in seen_params:
                seen_params.add(member.name)
                parameters.append(
                    {
                        "name": member.name,
                        "width_bits": _bit_width(member),
                    }
                )

        child_inst_syms: list[Any] = []
        for member in _iter_body_members(body, ast):
            if member.kind == ast.SymbolKind.Instance:
                child_def = member.definition.name
                instances.append(
                    {
                        "instance_name": member.name,
                        "module_type": child_def,
                        "orig_module_type": child_def,
                    }
                )
                child_inst_syms.append(member)
                for conn in member.portConnections:
                    pdir = _norm_dir(getattr(conn.port, "direction", "unknown"))
                    pw = _bit_width(conn.port)
                    expr = conn.getExpression() if hasattr(conn, "getExpression") else getattr(conn, "expression", None)
                    sigs: set[str] = set()
                    _collect_expr_names(expr, sigs)
                    for sig in sigs:
                        net_users[sig].append(("instance", member.name, child_def, pdir, pw))

        modules_by_name[def_name] = {
            "name": def_name,
            "orig_name": def_name,
            "lang": "verilog",
            "level": level,
            "loc": "",
            "parameters": parameters,
            "ports": ports,
            "instances": instances,
        }

        if level == 0 or instances:
            edges: list[dict[str, Any]] = []
            seen: set[tuple[str, str, str, str]] = set()
            for net, users in net_users.items():
                if len(users) < 2:
                    continue
                width = max((u[4] or 0) for u in users) or None
                drivers = [
                    u for u in users
                    if (u[0] == "boundary" and u[3] == "input") or (u[0] == "instance" and u[3] == "output")
                ]
                sinks = [
                    u for u in users
                    if (u[0] == "boundary" and u[3] == "output") or (u[0] == "instance" and u[3] == "input")
                ]
                if drivers and sinks:
                    for d in drivers:
                        for s in sinks:
                            if d[1] == s[1]:
                                continue
                            key = (d[1], s[1], net, "directed")
                            if key not in seen:
                                seen.add(key)
                                edges.append(
                                    {
                                        "from": {"kind": d[0], "instance": d[1], "module": d[2]},
                                        "to": {"kind": s[0], "instance": s[1], "module": s[2]},
                                        "direction": "directed",
                                        "net": net,
                                        "width_bits": width,
                                    }
                                )
                else:
                    u0 = users[0]
                    for u1 in users[1:]:
                        if u0[1] == u1[1]:
                            continue
                        key = (u0[1], u1[1], net, "undirected")
                        if key not in seen:
                            seen.add(key)
                            edges.append(
                                {
                                    "from": {"kind": u0[0], "instance": u0[1], "module": u0[2]},
                                    "to": {"kind": u1[0], "instance": u1[1], "module": u1[2]},
                                    "direction": "undirected",
                                    "net": net,
                                    "width_bits": width,
                                }
                            )
            scopes[def_name] = {"edges": edges}

        for child in child_inst_syms:
            _visit_instance(child, level + 1)

    # 先访问主顶层，再访问其余顶层（保证多模块目录也不漏）
    _visit_instance(primary_top, 0)
    for t in top_instances:
        if t is not primary_top:
            _visit_instance(t, 1)

    root_dir = files[0].parent if len(files) == 1 else Path(os.path.commonpath([str(f) for f in files]))
    ir_raw: dict[str, Any] = {
        "schema_version": "2.0",
        "parser": {
            "frontend": "pyslang",
            "version": getattr(pyslang, "__version__", "unknown"),
        },
        "source_files": [f.relative_to(root_dir).as_posix() for f in files],
        "top_module": primary_top.definition.name,
        "modules": modules_by_name,
        "scopes": scopes,
        "parse_warnings": warnings,
    }
    ir_raw["raw_digest"] = _compute_digest(ir_raw)
    return ir_raw
