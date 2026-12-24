"""从 Verilator AST 恢复绑定和局部逻辑，严格区分直接线网与表达式依赖。"""

import re


def walk(nodes):
    if isinstance(nodes, list):
        for item in nodes:
            yield from walk(item)
    elif isinstance(nodes, dict):
        yield nodes
        for key, val in nodes.items():
            if key.endswith("p") and isinstance(val, (dict, list)):
                yield from walk(val)


def access(nodes, names):
    """读写集合只描述整个过程或表达式的接口，不能据此推导端口直连。"""
    reads, writes = {}, {}
    for ref in walk(nodes):
        if ref["type"] == "VARREF":
            name = names.get(ref.get("varp"), ref.get("name"))
        elif ref["type"] == "VARXREF" and ref.get("addr") in names:
            name = names[ref["addr"]]
        else:
            continue
        mode = ref.get("access", "RD")
        if mode != "WR":
            reads[name] = None
        if mode != "RD":
            writes[name] = None
    return list(reads), list(writes)


def integer(literal):
    """返回已知整数，保留未知态和非整数的原始表示。"""
    m = re.fullmatch(r"(\d+)'(s?)([bdho])([0-9a-f]+)", literal.lower())
    if not m:
        return int(literal) if literal.isdecimal() else None
    width, signed, radix, digits = m.groups()
    value = int(digits, {"h": 16, "o": 8, "d": 10, "b": 2}[radix])
    if signed and value and value.bit_length() == int(width):
        value -= 1 << int(width)
    return value


BINARY = {
    "ADD": "+",
    "SUB": "-",
    "MUL": "*",
    "MULS": "*",
    "DIV": "/",
    "DIVS": "/",
    "MODDIV": "%",
    "MODDIVS": "%",
    "POW": "**",
    "AND": "&",
    "OR": "|",
    "XOR": "^",
    "LOGAND": "&&",
    "LOGOR": "||",
    "SHIFTL": "<<",
    "SHIFTR": ">>",
    "SHIFTRS": ">>>",
    "EQ": "==",
    "NEQ": "!=",
    "EQCASE": "===",
    "NEQCASE": "!==",
    "LT": "<",
    "GT": ">",
    "GTE": ">=",
    "LTE": "<=",
    "LTS": "<",
    "GTS": ">",
    "GTES": ">=",
    "LTES": "<=",
}
UNARY = {
    "NOT": "~",
    "LOGNOT": "!",
    "NEGATE": "-",
    "REDOR": "|",
    "REDAND": "&",
    "REDXOR": "^",
}


def _select(node, base, index, width):
    # SEL 的 lsb 是扁平向量内的偏移，不能直接当成源文件下标。
    low = integer(index)
    bounds = re.fullmatch(r"\[(-?\d+):(-?\d+)\]", node.get("declRange", ""))
    item = node.get("declElWidth", 1)
    if not width or not item:
        raise ValueError("SEL")
    if item != 1:
        if low is None or low % item or width % item:
            # Verilator 的动态下标按位寻址，不可直接用作多维数组的元素下标。
            return _select({}, "bits(" + base + ")", index, width)
        low, width = low // item, width // item
    if low is None:
        if bounds and (int(bounds[2]) or int(bounds[1]) < 0):
            return _select({}, "bits(" + base + ")", index, width)
        return f"{base}[{index}]" if width == 1 else f"{base}[{index} +: {width}]"
    high = low + width - 1
    if bounds:
        first, last = int(bounds[1]), int(bounds[2])
        step = 1 if first >= last else -1
        high, low = last + step * high, last + step * low
    return f"{base}[{low}]" if width == 1 else f"{base}[{high}:{low}]"


def expression(nodes, names, types):
    """用展开后的实际操作数生成可读的表达式；遇到未知节点禁止透传其子节点。"""

    def fmt(n):
        if isinstance(n, list):
            if len(n) != 1:
                raise ValueError("LIST")
            n = n[0]
        kind = n["type"]
        if kind == "VARREF":
            return names.get(n.get("varp"), n["name"])
        if kind == "VARXREF":
            if n.get("addr") in names:
                return names[n["addr"]]
            raise ValueError(f"{n.get('dotted', '?')}.{n['name']}")
        if kind == "CONST":
            return n["name"]
        if kind in BINARY:
            return f"({fmt(n['lhsp'])} {BINARY[kind]} {fmt(n['rhsp'])})"
        if kind in UNARY:
            return UNARY[kind] + fmt(n["lhsp"])
        if kind == "COND":
            return f"({fmt(n['condp'])} ? {fmt(n['thenp'])} : {fmt(n['elsep'])})"
        if kind == "SEL":
            width = n.get("widthConst")
            if width is None and n.get("widthp"):
                width = integer(fmt(n["widthp"]))
            base = fmt(n["fromp"])
            dtype = types.get(n["fromp"][0].get("dtypep"), {})
            if not n.get("declRange") and dtype.get("type") == "PACKARRAYDTYPE":
                # 多维下标可能已被合并成绝对位偏移，避免把位偏移误标为外层下标。
                base = "bits(" + base + ")"
            return _select(n, base, fmt(n["lsbp"]), width)
        if kind == "ARRAYSEL":
            idx = fmt(n["bitp"])
            index = integer(idx)
            dtype = types.get(n["fromp"][0].get("dtypep"), {})
            bounds = re.fullmatch(r"\[(-?\d+):(-?\d+)\]", dtype.get("declRange", ""))
            if not bounds:
                raise ValueError("ARRAYSEL")
            offset = min(int(bounds[1]), int(bounds[2]))
            if index is not None:
                idx = str(index + offset)
            elif offset:
                idx = f"({idx} + {offset})"
            return f"{fmt(n['fromp'])}[{idx}]"
        if kind == "COUNTONES":
            return "$countones(" + fmt(n["lhsp"]) + ")"
        if kind in ("STREAML", "STREAMR"):
            direction = "<<" if kind == "STREAML" else ">>"
            size = integer(fmt(n["rhsp"]))
            if not size or size < 0:
                raise ValueError(kind)
            chunk = str(size) if size != 1 else ""
            return "{" + direction + chunk + "{" + fmt(n["lhsp"]) + "}}"
        if kind == "CONCAT":
            return "{" + fmt(n["lhsp"]) + ", " + fmt(n["rhsp"]) + "}"
        if kind == "REPLICATE":
            return "{" + fmt(n["countp"]) + "{" + fmt(n["srcp"]) + "}}"
        if kind in ("EXTEND", "EXTENDS", "SIGNED", "UNSIGNED"):
            return f"{kind}({fmt(n['lhsp'])})"
        if kind == "FUNCREF":
            args = ", ".join(fmt(arg["exprp"]) for arg in n.get("argsp", []))
            return f"{n['name']}({args})"
        raise ValueError(kind)

    reads, writes = access(nodes, names)
    refs = list(dict.fromkeys(reads + writes))
    op = nodes[0]["type"] if len(nodes) == 1 else "LIST"
    try:
        text = fmt(nodes)
        kind = {"VARREF": "net", "VARXREF": "net", "CONST": "const"}.get(op, "expr")
    except (ValueError, KeyError, TypeError) as exc:
        text, kind = f"? {exc}({', '.join(refs)})", "unknown"
    return dict(kind=kind, op=op, raw_expr=text, refs=refs, reads=reads, writes=writes)


def event_roles(stmt, edges, names):
    """仅处理简单边沿。异步复位必须同时出现在敏感表和过程首层判断中。"""
    signals = set()
    for edge in edges:
        expr = edge.get("sensp", [])
        if len(expr) != 1 or expr[0]["type"] not in ("VARREF", "VARXREF"):
            return {}
        refs, _ = access(expr, names)
        if len(refs) != 1:
            return {}
        signals.add(refs[0])
    if len(signals) == 1:
        return {signals.pop(): "clock"}
    body = stmt.get("stmtsp", [])
    while len(body) == 1 and body[0]["type"] == "BEGIN":
        body = body[0].get("stmtsp", [])
    if len(body) != 1 or body[0]["type"] != "IF":
        return {}
    refs, _ = access(body[0].get("condp", []), names)
    if len(refs) != 1 or refs[0] not in signals or len(signals) != 2:
        return {}
    return {wire: "reset" if wire == refs[0] else "clock" for wire in sorted(signals)}


def local_logic(stmt, names, source, nets, types):
    """提取连续赋值，并按过程整体记录行为驱动、控制和时钟，不伪造过程内部电路。"""
    keyword = stmt.get("keyword")
    if keyword == "cont_assign":
        for sub in stmt.get("stmtsp", []):
            yield from local_logic(sub, names, source, nets, types)
    elif stmt["type"] in ("ASSIGNW", "ASSIGN"):
        lhs = expression(stmt["lhsp"], names, types)
        rhs = expression(stmt["rhsp"], names, types)
        kind = rhs["kind"]
        outputs = lhs["writes"] or lhs["refs"][:1]
        if not outputs:
            return
        if "unknown" in (lhs["kind"], rhs["kind"]):
            kind = "unknown"
        elif kind == "net":
            width = nets.get(outputs[0], {}).get("width_bits")
            same = width and width == nets.get(rhs["refs"][0], {}).get("width_bits")
            kind = "alias" if same and lhs["kind"] == "net" else "expr"
        yield dict(
            kind=kind,
            source=source(stmt),
            lhs=outputs[0],
            outputs=outputs,
            lhs_expr=lhs["raw_expr"],
            raw_expr=rhs["raw_expr"],
            op=rhs["op"],
            rhs_refs=list(dict.fromkeys(rhs["refs"] + lhs["reads"])),
        )
    elif stmt["type"] == "ALWAYS":
        reads, writes = access(stmt, names)
        outputs = [name for name in writes if name in nets]
        if not outputs:
            return
        edges = [
            n
            for n in walk(stmt.get("sentreep", []))
            if n["type"] == "SENITEM" and n.get("edgeType") in ("POS", "NEG", "BOTH")
        ]
        kind = "seq" if edges or keyword == "always_ff" else "comb"
        if keyword == "always_latch":
            kind = "latch"
        targets = {}
        by_net = {wire: [] for wire in outputs}
        for n in walk(stmt):
            if n["type"] not in ("ASSIGN", "ASSIGNDLY") or not n.get("lhsp"):
                continue
            dest = expression(n["lhsp"], names, types)
            text = dest["raw_expr"]
            targets[text] = None
            for wire in dest["writes"]:
                if wire in by_net and text not in by_net[wire]:
                    by_net[wire].append(text)
        yield dict(
            kind=kind,
            source=source(stmt),
            lhs=outputs[0],
            outputs=outputs,
            lhs_expr=", ".join(targets),
            write_targets=by_net,
            **({"event_roles": event_roles(stmt, edges, names)} if edges else {}),
            raw_expr=keyword or "always",
            rhs_refs=[name for name in reads if name in nets],
        )
