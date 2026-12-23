#!/usr/bin/env python3
"""把完整 RTL 解析结果组织为指定实例作用域的工程视图。"""

import argparse

import json
from pathlib import Path
import re

if __package__:
    from .rtl_expr import integer
else:
    from rtl_expr import integer


def read_json(path):
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def create_file(path, content):
    # 仅创建新文件，避免与 RTL、输入 JSON 或已编辑的图纸重名。
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(content)


def resolve(raw, scope):
    """逐层沿实际例化关系解析路径，不能用原始类型代替特化后的定义。"""
    if raw.get("schema_version") != "2.1":
        raise ValueError(
            "设计模式需要 2.1 版完整 IR，请用同版解析器重新解析，勿使用 --brief"
        )
    path = key = raw["top_module"]
    scope = scope or path
    while scope != path:
        children = {
            path + "." + inst["instance_name"]: inst["module_type"]
            for inst in raw["modules"][key]["instances"]
        }
        matches = [k for k in children if k == scope or scope.startswith(k + ".")]
        if len(matches) != 1:
            raise ValueError(f"实例路径 {scope} 无法从 {path} 唯一定位，请从顶层名开始")
        path = matches[0]
        key = children[path]
    if raw["modules"][key]["kind"] != "MODULE":
        raise ValueError(f"{scope} 不是模块实例")
    return key


def parameters(module):
    result = []
    for p in module["parameters"]:
        if p.get("local"):
            continue
        literal = p["value"] or "?"
        value = integer(literal)
        if value is not None and abs(value) <= 9999:
            literal = str(value)
        result.append(f"{p['name']} = {literal}")
    return result


def declarations(mod):
    return {**{p["name"]: p for p in mod["ports"]}, **mod["interface_ports"]}


def bit_range(label, width):
    match = re.fullmatch(r".+\[(\d+)(?::(\d+))?\]", label)
    if not match:
        return None
    a, b = int(match[1]), int(match[2] or match[1])
    return (min(a, b), max(a, b)) if abs(a - b) + 1 == width else None


def split_drivers(pins):
    """一条总线可以由多个不重叠的位段分别驱动。"""
    ranges = [bit_range(p["label"], p["width"]) for p in pins]
    if None in ranges:
        return False
    ranges.sort()
    return all(b < c for (_, b), (c, _) in zip(ranges, ranges[1:]))


class Sheet:
    def __init__(self, raw, scope, key):
        self.raw = raw
        self.scope = scope
        self.mod = raw["modules"][key]
        self.data = raw["scopes"][key]
        self.nodes = []
        self.nets = {}
        self.pins = {}
        self.issues = [w for w in raw["parse_warnings"] if w.startswith("%Warning")]
        self.interfaces = []

    def node(self, kind, name, typ, source="", params=None):
        node = dict(
            id=f"n{len(self.nodes) + 1}",
            kind=kind,
            name=name,
            type=typ,
            source=source,
            params=params or [],
            pins=[],
            child_page=None,
        )
        self.nodes.append(node)
        return node

    def pin(self, node, name, direction, meta, wire, kind="net", label=None, key=None):
        width = meta.get("width_bits")
        p = dict(
            id=f"p{len(self.pins) + 1}",
            name=name,
            dir=direction,
            width=width,
            range=meta.get("range") or "",
            kind=kind,
            label=label or wire,
            net=None,
            source=meta.get("source", ""),
        )
        if wire is not None:
            decl = self.data["nets"].get(wire, {})
            net = self.nets.setdefault(
                key or wire,
                dict(
                    id=f"w{len(self.nets) + 1}",
                    name=wire,
                    width=decl.get("width_bits", width),
                    pins=[],
                ),
            )
            p["net"] = net["id"]
            net["pins"].append(p["id"])
            if kind == "net" and width and net["width"] and width != net["width"]:
                self.issues.append(f"{node['name']}.{name} 与 {wire} 位宽不一致")
        if kind == "unknown" or direction == "?":
            self.issues.append(f"{node['name']}.{name} 的方向或绑定待核实")
        if width is None and kind not in ("unknown", "nc"):
            self.issues.append(f"{node['name']}.{name} 的位宽待核实")
        self.pins[p["id"]] = p
        node["pins"].append(p)

    def interface(self, node, name, role, base, boundary=False):
        # 按接口实例、成员名和下标分开；从模块内看，边界端口的方向相反。
        if not role["complete"] or not base:
            self.pin(node, name, "?", {}, None, "unknown", base or "?")
        for field, meta in role["members"].items():
            direction = port_dir(meta["direction"], boundary)
            if base:
                self.pin(node, name + "." + field, direction, meta, base + "." + field)

    def boundary(self):
        groups = {}
        for name, decl in declarations(self.mod).items():
            direction = decl.get("direction", "interface")
            if direction not in groups:
                groups[direction] = self.node(
                    "boundary",
                    self.mod["orig_name"],
                    direction.title(),
                    self.mod["source"],
                )
            node = groups[direction]
            if "interface" in decl:
                self.interface(node, name, decl["interface"], name, True)
            else:
                self.pin(node, name, port_dir(direction, True), decl, name)

    def binding(self, node, name, decl, pin):
        if "interface" in decl:
            self.interface(node, name, decl["interface"], pin.get("raw_expr"))
            return
        direct = port_dir(decl["direction"])
        kind = pin.get("kind", "unknown")
        text = pin.get("raw_expr") or "?"
        meta = {**decl, "source": pin.get("source", "")}
        if kind in ("unconnected", "const", "unknown"):
            if kind == "unconnected":
                kind, text = "nc", "NC"
            self.pin(node, name, direct, meta, None, kind, text)
        elif kind == "net":
            self.pin(node, name, direct, meta, text)
        elif len(pin["refs"]) == 1 and pin["op"] in ("SEL", "ARRAYSEL"):
            self.pin(node, name, direct, meta, pin["refs"][0], "slice", text)
        elif direct in ("in", "out"):
            # 单独表达运算，不能把多个操作数直接接到同一个端口。
            gate = self.node("logic", f"{node['name']}.{name}", text, pin["source"])
            key = ("expr", node["id"], name)
            self.pin(node, name, direct, meta, text, "expr", key=key)
            reverse = "out" if direct == "in" else "in"
            self.pin(
                gate,
                "result" if reverse == "out" else "value",
                reverse,
                meta,
                text,
                "expr",
                key=key,
            )
            for wire in pin["refs"]:
                mode = "out" if wire in pin["writes"] else "in"
                self.pin(gate, wire, mode, self.data["nets"].get(wire, {}), wire)
        else:
            self.pin(node, name, direct, meta, None, "unknown", text)

    def instance(self, inst):
        sub = self.raw["modules"].get(inst["module_type"])
        name, typ = inst["instance_name"], inst["orig_module_type"]
        if sub and sub["kind"] == "IFACE":
            self.interfaces.append(dict(name=name, type=typ))
            if not inst["pins"]:
                return
        node = self.node(
            "interface" if sub and sub["kind"] == "IFACE" else "instance",
            name,
            typ,
            inst["source"],
            parameters(sub) if sub else [],
        )
        if not sub:
            self.issues.append(f"{name} 找不到模块定义")
        decls = declarations(sub) if sub else {}
        pins = {p["port"]: p for p in inst["pins"]}
        if len(pins) != len(inst["pins"]):
            raise ValueError(f"{name} 存在重名端口，不能核对绑定")
        for port, decl in decls.items():
            self.binding(node, port, decl, pins.pop(port, {}))
        for port, pin in pins.items():
            self.pin(node, port, "?", pin, None, "unknown", pin["raw_expr"] or "?")

    def logic(self, a):
        labels = {
            "alias": "assign",
            "expr": "assign",
            "const": "constant",
            "comb": "combinational",
            "seq": "clocked",
            "latch": "latch",
            "unknown": "unresolved",
        }
        kind = a["kind"]
        proc = kind in ("comb", "seq", "latch")
        if kind == "unknown":
            self.issues.append(f"{a['source']} 的赋值待核实")
        node = self.node(
            "logic",
            labels[kind],
            a["raw_expr"] if not proc else a["raw_expr"] + " · " + a["source"],
            a["source"],
        )
        for wire in a["rhs_refs"]:
            self.pin(node, wire, "in", self.data["nets"].get(wire, {}), wire)
        for wire in a["outputs"]:
            meta = self.data["nets"].get(wire, {})
            dest = a["lhs_expr"]
            part = re.fullmatch(re.escape(wire) + r"\[(\d+)(?::(\d+))?\]", dest)
            if part and "unpacked" not in (meta.get("range") or ""):
                width = abs(int(part[1]) - int(part[2] or part[1])) + 1
                self.pin(node, dest, "out", {"width_bits": width}, wire, "slice", dest)
            else:
                self.pin(node, wire, "out", meta, wire)

    def finish(self):
        for net in self.nets.values():
            pins = [self.pins[k] for k in net["pins"]]
            drivers = [p for p in pins if p["dir"] == "out"]
            if not drivers and all(p["dir"] == "in" for p in pins):
                self.issues.append(f"{net['name']} 的驱动端待核实")
            if len(drivers) > 1 and not split_drivers(drivers):
                self.issues.append(f"{net['name']} 有多个驱动端，需核实位段或使能条件")
        return dict(
            version=1,
            top=self.raw["top_module"],
            scope=self.scope,
            module=self.mod["orig_name"],
            source=self.mod["source"],
            config=self.raw["config"],
            params=parameters(self.mod),
            issues=list(dict.fromkeys(self.issues)),
            interfaces=self.interfaces,
            nodes=self.nodes,
            nets=list(self.nets.values()),
            page=1,
            pages=1,
        )


def port_dir(direction, boundary=False):
    return {
        "input": "out" if boundary else "in",
        "output": "in" if boundary else "out",
        "inout": "io",
    }.get(direction, "?")


def build_view(raw, scope=None):
    scope = scope or raw.get("top_module")
    key = resolve(raw, scope)
    sheet = Sheet(raw, scope, key)
    sheet.boundary()
    for inst in sheet.mod["instances"]:
        sheet.instance(inst)
    for assign in sheet.data["assigns"]:
        sheet.logic(assign)
    return sheet.finish()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ir", type=Path, required=True)
    parser.add_argument("--scope", help="完整实例路径，默认顶层")
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        view = build_view(read_json(args.ir), args.scope)
        create_file(args.output, json.dumps(view, ensure_ascii=False, indent=2) + "\n")
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as e:
        parser.error(str(e))
    print(
        f"{view['scope']}：{len(view['nodes'])} 个图元，{len(view['nets'])} 条网络，{len(view['issues'])} 项待核实。"
    )


if __name__ == "__main__":
    main()
