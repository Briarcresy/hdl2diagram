"""使用 pyslang 展开实际实例。只将直接绑定和简单别名认定为已核实。"""

import os
from pathlib import Path
from typing import Any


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
        if (
            t is None
            and hasattr(sym, "internalSymbol")
            and sym.internalSymbol is not None
        ):
            t = getattr(sym.internalSymbol, "type", None)
        if t is not None:
            w = getattr(t, "bitWidth", None)
            if isinstance(w, int) and w > 0:
                return w
    except Exception:
        pass
    return None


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


def build(files, args, rtl):
    import pyslang as sl
    from pyslang import ast, syntax

    sm = sl.SourceManager()
    for folder in args.incdir:
        if not Path(folder).is_dir():
            raise ValueError(f"包含目录不存在：{folder}")
        sm.addUserDirectories(str(Path(folder).resolve()))
    bag = sl.Bag()
    pp = sl.parsing.PreprocessorOptions()
    pp.predefines = args.define
    bag.preprocessorOptions = pp
    if args.top:
        opts = ast.CompilationOptions()
        opts.topModules = {args.top}
        bag.compilationOptions = opts
    comp = ast.Compilation(bag)
    aliases = {}
    for index, f in enumerate(files):
        if os.name != "nt" or str(f).isascii():
            tree = syntax.SyntaxTree.fromFile(str(f), sm, bag)
        else:
            # 部分 Windows 版 slang 使用本机代码页打开文件。由 Python 读取，
            # 给编译器分配唯一的 ASCII 文件名，诊断和图纸仍引用用户源文件。
            name = f"hdl_source_{index}{f.suffix}"
            aliases[name] = str(f)
            parent = (
                f.parent
                if str(f.parent).isascii()
                else Path(f.anchor) / "__hdl2diagram__" / str(index)
            )
            tree = syntax.SyntaxTree.fromText(
                f.read_text(encoding="utf-8-sig"), sm, name, str(parent / name), bag
            )
        comp.addSyntaxTree(tree)
    tops = list(comp.getRoot().topInstances)
    diags = comp.getAllDiagnostics()
    report = sl.DiagnosticEngine.reportAll(sm, diags)
    for alias, original in aliases.items():
        report = report.replace(alias, original)
    if any(d.isError() for d in diags):
        raise ValueError(report)
    if len(tops) != 1:
        raise ValueError("请用 --top 指定唯一顶层：" + ", ".join(t.name for t in tops))
    warnings = ["%Warning " + report] if report else []
    modules = {}

    def loc(sym):
        filename = str(sm.getFileName(sym.location))
        return f"{aliases.get(filename, filename)}:{sm.getLineNumber(sym.location)}"

    def visit(inst, depth):
        key = inst.hierarchicalPath
        body = inst.body
        nets, ports, children, assigns = {}, [], [], []
        issues = {}

        def meta(sym):
            width = _bit_width(sym)
            if (
                not width
                or not sym.type.isIntegral
                or sym.type.isPackedArray
                and sym.type.elementType.bitWidth > 1
            ):
                issues[sym.hierarchicalPath] = loc(sym)
            return dict(
                width_bits=width,
                range=str(sym.type.fixedRange)
                if width and width > 1 and sym.type.hasFixedRange
                else "",
                source=loc(sym),
            )

        for port in body.portList:
            if not hasattr(port, "direction"):
                raise ValueError("接口端口需要 Verilator，请切换后端")
            ports.append(
                dict(name=port.name, direction=_norm_dir(port.direction), **meta(port))
            )
        for m in _iter_body_members(body, ast):
            name = m.hierarchicalPath.removeprefix(key + ".")
            if m.kind in (ast.SymbolKind.Net, ast.SymbolKind.Variable):
                nets[name] = meta(m)
                if getattr(m, "initializer", None) is not None:
                    issues[name] = loc(m)
            elif m.kind == ast.SymbolKind.Instance:
                if m.definition.definitionKind != ast.DefinitionKind.Module:
                    raise ValueError("接口或非模块实例需要 Verilator")
                visit(m, depth + 1)
                pins = []
                for conn in m.portConnections:
                    p = conn.port
                    e = conn.expression
                    if isinstance(e, ast.AssignmentExpression):
                        e = e.left
                    text = str(e.syntax).strip() if e is not None and e.syntax else ""
                    kind = "unconnected" if e is None else "unknown"
                    if isinstance(e, ast.NamedValueExpression) and e.symbol.kind in (
                        ast.SymbolKind.Net,
                        ast.SymbolKind.Variable,
                    ):
                        text = e.symbol.hierarchicalPath.removeprefix(key + ".")
                        kind = "net"
                    elif isinstance(e, ast.IntegerLiteral):
                        kind = "const"
                        text = str(e.value)
                    if kind == "unknown":
                        issues[f"{name}.{p.name}"] = loc(m)
                    pins.append(
                        dict(
                            port=p.name,
                            direction=_norm_dir(p.direction),
                            kind=kind,
                            raw_expr=text,
                            refs=[text] if kind == "net" else [],
                            writes=[],
                            op="",
                            source=loc(m),
                            width_bits=_bit_width(p),
                        )
                    )
                children.append(
                    dict(
                        instance_name=name,
                        module_type=m.hierarchicalPath,
                        orig_module_type=m.definition.name,
                        source=loc(m),
                        pins=pins,
                    )
                )
            elif m.kind == ast.SymbolKind.ContinuousAssign:
                a = m.assignment
                if isinstance(a, ast.AssignmentExpression) and all(
                    isinstance(x, ast.NamedValueExpression)
                    and x.symbol.kind in (ast.SymbolKind.Net, ast.SymbolKind.Variable)
                    for x in (a.left, a.right)
                ):
                    lhs, rhs = [
                        x.symbol.hierarchicalPath.removeprefix(key + ".")
                        for x in (a.left, a.right)
                    ]
                    assigns.append(
                        dict(
                            kind="alias",
                            lhs=lhs,
                            lhs_expr=lhs,
                            outputs=[lhs],
                            raw_expr=rhs,
                            rhs_refs=[rhs],
                            source=loc(m),
                        )
                    )
                else:
                    issues["assign " + loc(m)] = loc(m)
            elif m.kind == ast.SymbolKind.ProceduralBlock or "Primitive" in str(m.kind):
                issues["logic " + loc(m)] = loc(m)
        if issues:
            warnings.append(f"{key} 有 {len(issues)} 项局部逻辑或绑定需核实")
        params = [
            dict(
                name=p.name,
                value=str(p.value) if hasattr(p, "value") else None,
                local=p.isLocalParam,
            )
            for p in body.parameters
        ]
        modules[key] = dict(
            name=key,
            orig_name=inst.definition.name,
            kind="MODULE",
            level=depth,
            source=loc(inst.definition),
            ports=ports,
            parameters=params,
            interface_ports={},
            instances=children,
            nets=nets,
            unresolved_refs=issues,
            assigns=assigns,
        )

    visit(tops[0], 0)
    rtl.annotate_timing(modules)
    scopes = {k: rtl.derive_scope(v, modules, warnings) for k, v in modules.items()}
    for module in modules.values():
        for field in ("nets", "assigns", "unresolved_refs"):
            del module[field]
    return dict(
        schema_version="2.1",
        parser=dict(frontend="pyslang", version=sl.__version__),
        config=dict(defines=args.define, incdirs=args.incdir),
        top_module=tops[0].hierarchicalPath,
        modules=modules,
        scopes=scopes,
        parse_warnings=warnings,
    )
