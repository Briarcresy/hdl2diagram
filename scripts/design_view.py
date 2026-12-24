#!/usr/bin/env python3
"""把完整 RTL 解析结果组织为指定实例作用域的工程视图。"""

import argparse

import json
from pathlib import Path
import re

if __package__:
    from .hdl2diagram.rtl_expr import integer
else:
    from hdl2diagram.rtl_expr import integer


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
    if not raw.get("capabilities", {}).get("design", True):
        raise ValueError(
            "静态结果只能用于展示图。请提供已生成的 Verilog/SV 并使用 Verilator 或 pyslang 展开。"
        )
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


def parameter_value(literal):
    value = integer(literal)
    if value is not None and abs(value) <= 9999:
        return str(value)
    # 前端会把部分长字符串折成位向量。仅在字符逐字节等价时改写为字符串字面量。
    m = re.fullmatch(r"(\d+)'h([0-9a-fA-F]{16,})", literal)
    if m and len(m[2]) % 2 == 0 and int(m[1]) == 4 * len(m[2]):
        data = bytes.fromhex(m[2])
        if all(32 <= b < 127 and b not in (34, 92) for b in data):
            return '"' + data.decode("ascii") + '"'
    return literal


def parameters(module):
    result = []
    for p in module["parameters"]:
        if p.get("local"):
            continue
        literal = parameter_value(p["value"] or "?")
        result.append(f"{p['name']} = {literal}")
    return result


def declarations(mod):
    return {**{p["name"]: p for p in mod["ports"]}, **mod["interface_ports"]}


def selection(wire, meta, text):
    """将静态选择换算为（非打包下标、元素内最低位、最高位），不展开大数组。"""
    flat = text.startswith(f"bits({wire})[")
    base = f"bits({wire})" if flat else wire
    if not re.fullmatch(re.escape(base) + r"(?:\[-?\d+(?::-?\d+)?\])+", text):
        return None
    indices = [
        (int(a), int(b or a))
        for a, b in re.findall(r"\[(-?\d+)(?::(-?\d+))?\]", text[len(base) :])
    ]
    dims = meta.get("unpacked_dims", [])
    width = meta.get("element_bits" if dims else "width_bits")
    if not width or len(indices) < len(dims) or (dims and flat):
        return None
    address = []
    for dim in dims:
        a, b = indices.pop(0)
        bounds = re.fullmatch(r"\[(-?\d+):(-?\d+)\]", dim)
        if not bounds:
            return None
        left, right = map(int, bounds.groups())
        if a != b or not min(left, right) <= a <= max(left, right):
            return None
        address.append(a)
    packed = meta.get("element_range" if dims else "range") or ""
    axes = re.findall(r"(-?\d+):(-?\d+)", packed)
    if flat or not axes:
        axes = [(width - 1, 0)]
    if len(indices) > len(axes):
        return None
    low = 0
    for i, (a, b) in enumerate(indices):
        left, right = map(int, axes[i])
        if min(a, b) < min(left, right) or max(a, b) > max(left, right):
            return None
        if a != b and i != len(indices) - 1:
            return None
        stride, rem = divmod(width, abs(left - right) + 1)
        if rem:
            return None
        low += min(abs(a - right), abs(b - right)) * stride
        width = (abs(a - b) + 1) * stride
    return tuple(address), low, low + width - 1


def split_drivers(wire, meta, pins):
    """同一过程可反复写同一位段。不同过程或实例必须写入互不重叠的位段。"""
    seen = []
    for p in pins:
        if p["kind"] != "slice":
            return False
        regions = []
        for text in p["label"].split(", "):
            region = selection(wire, meta, text)
            if not region:
                return False
            addr, lo, hi = region
            if any(addr == k and lo <= b and a <= hi for k, a, b in seen):
                return False
            regions.append(region)
        seen.extend(regions)
    return True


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
        self.issues.extend(
            f"{name} 的层次引用待核实（{source}）"
            for name, source in self.data.get("unresolved_refs", {}).items()
        )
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
        issue_count = len(self.issues)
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
        dims = meta.get("unpacked_dims")
        if dims:
            p.update(
                unpacked_dims=dims,
                element_bits=meta.get("element_bits"),
                element_range=meta.get("element_range"),
            )
        if wire is not None:
            decl = self.data["nets"].get(wire, {})
            role = decl.get("signal_role") if kind == "net" else meta.get("signal_role")
            if role and kind in ("net", "expr"):
                p["signal_role"] = role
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
            if (
                kind == "net"
                and dims
                and decl
                and (
                    dims != decl.get("unpacked_dims")
                    or meta.get("element_bits") != decl.get("element_bits")
                )
            ):
                self.issues.append(
                    f"{node['name']}.{name} 与 {wire} 的数组维度或元素宽度不同"
                )
        if (
            width is None
            and not (dims and all(dims) and p["element_bits"])
            and kind not in ("unknown", "nc")
        ):
            self.issues.append(f"{node['name']}.{name} 的位宽待核实")
        if kind == "unknown" or direction == "?":
            self.issues.append(f"{node['name']}.{name} 的方向或绑定待核实")
        if len(self.issues) > issue_count:
            p["pending"] = True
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
        contents = self.raw["scopes"].get(inst["module_type"], {})
        if sub:
            node["has_clocked_logic"] = any(
                a["kind"] == "seq" for a in contents.get("assigns", ())
            )
        else:
            self.issues.append(f"{name} 找不到模块定义")
        decls = declarations(sub) if sub else {}
        pins = {p["port"]: p for p in inst["pins"]}
        if len(pins) != len(inst["pins"]):
            raise ValueError(f"{name} 存在重名端口，不能核对绑定")
        for port, decl in decls.items():
            pin = pins.pop(port, {})
            if pin.get("kind") == "expr":
                # 运算结果接到形参，不能把形参的用途套到每一个操作数上。
                formal = contents.get("nets", {}).get(port, {})
                decl = {**decl, "signal_role": formal.get("signal_role")}
            self.binding(node, port, decl, pin)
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
            if proc:
                targets = a.get("write_targets", {}).get(wire, [])
                dest = ", ".join(targets) or wire
            if dest == wire:
                self.pin(node, wire, "out", meta, wire)
                continue
            part = selection(wire, meta, dest)
            if part:
                _, low, high = part
                self.pin(
                    node,
                    dest,
                    "out",
                    {"width_bits": high - low + 1},
                    wire,
                    "slice",
                    dest,
                )
            else:
                # 按过程汇总多次写入，保留动态下标，不推断驱动范围。
                self.pin(node, wire, "out", meta, wire, "slice", dest)

    def finish(self):
        for net in self.nets.values():
            pins = [self.pins[k] for k in net["pins"]]
            drivers = [p for p in pins if p["dir"] == "out"]
            issue_count = len(self.issues)
            if not drivers and all(p["dir"] == "in" for p in pins):
                self.issues.append(f"{net['name']} 的驱动端待核实")
            if len(drivers) > 1 and not split_drivers(
                net["name"], self.data["nets"].get(net["name"], {}), drivers
            ):
                self.issues.append(f"{net['name']} 有多个驱动端，需核实位段或使能条件")
            if len(self.issues) > issue_count:
                for p in pins:
                    p["pending"] = True
        for name, params in [(self.scope, parameters(self.mod))] + [
            (n["name"], n["params"]) for n in self.nodes
        ]:
            for param in params:
                if param.endswith(" = ?"):
                    self.issues.append(f"{name} 的参数值待核实（{param}）")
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
