#!/usr/bin/env python3
"""从 SVG 可见文字、端口及实际线段端点复核 RTL 设计图。"""

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re
import subprocess
from types import SimpleNamespace
import xml.etree.ElementTree as ET

if __package__:
    from . import svg_check
    from .hdl2diagram.design_layout import port_text, signal_kind
    from .hdl2diagram.design_legend import (
        GROUPS,
        chinese_labels,
        MARKS,
        PAGES,
        PALETTE,
        PORTS,
        SIGNALS,
        line_width,
        pin_color,
    )
    from .design_view import build_view, read_json, resolve
else:
    import svg_check
    from hdl2diagram.design_layout import port_text, signal_kind
    from hdl2diagram.design_legend import (
        GROUPS,
        chinese_labels,
        MARKS,
        PAGES,
        PALETTE,
        PORTS,
        SIGNALS,
        line_width,
        pin_color,
    )
    from design_view import build_view, read_json, resolve


def coord(el, x="x", y="y"):
    pt = float(el.attrib[x]), float(el.attrib[y])
    if not all(map(math.isfinite, pt)):
        raise ValueError("坐标不是有限数")
    return pt


def only(parent, tag):
    return [e for e in parent if svg_check.local(e.tag) == tag]


def invisible(value):
    return "".join((value or "").lower().split()) in svg_check.WHITE | {
        "none",
        "transparent",
        "",
    }


def check_occlusion(root, body):
    """检查文字标签上方的实心遮挡，区分页眉坐标和图纸内部坐标。"""
    dx, dy = map(int, re.findall(r"-?\d+", body.get("transform")))
    members = set(body.iter())
    covers = []
    for el in reversed(list(root.iter())):
        tag = svg_check.local(el.tag)
        if tag not in ("text", "tspan", "rect"):
            continue
        x, y = coord(el)
        if el in members:
            x, y = x + dx, y + dy
        if tag == "rect":
            if el.get("fill") not in ("none", "transparent"):
                w, h = coord(el, "width", "height")
                covers.append((x, y, x + w, y + h))
        elif any(
            left < x < right and top < y - 3 < bottom
            for left, top, right, bottom in covers
        ):
            raise ValueError(f"{el.get('id') or el.text} 被后绘制的矩形遮挡")


class Drawing:
    """工程图采用单一坐标系。在不能可靠测量的图元上拒绝给出通过结论。"""

    def __init__(self, root, view, errors):
        self.view = view
        self.root = root
        self.errors = errors
        self.ids = {e.get("id"): e for e in root.iter() if e.get("id")}
        self.labels_zh = chinese_labels(view) if self.root.get("lang") == "zh" else {}
        self.points = {}
        self.pins = {}
        self.labels = set()
        self.stubs = set()
        self.nets = {w["id"]: w for w in view["nets"]}

    def require(self, key, tag):
        el = self.ids.get(key)
        if el is None or svg_check.local(el.tag) != tag:
            raise ValueError(f"缺少 {tag} 图元 {key}")
        return el

    def text(self, key, expected, box=None):
        el = self.require(key, "text")
        expected = self.labels_zh.get(key, expected)
        actual = "".join(el.itertext())
        if actual != expected:
            self.errors.append(f"{key} 文字不符，预期 {expected}，实际 {actual}")
        if box:
            x, y = coord(el)
            r = self.ids[box]
            left, top = coord(r)
            w, h = coord(r, "width", "height")
            if not (
                left < x < left + w and top < y < top + h and el.get("data-box") == box
            ):
                self.errors.append(f"{key} 不在所属模块 {box} 内")
        return coord(el)

    def legend(self):
        group = self.require("legend", "g")
        for title, entries in GROUPS.items():
            self.text("legend-" + title.lower(), title.upper())
            for kind, label in entries.items():
                key = "sample-" + kind
                self.text("key-" + kind, label)
                mark = self.require(key, "text" if kind in MARKS else "rect")
                if mark not in group or self.ids["key-" + kind] not in group:
                    self.errors.append(f"{kind} 不在图例中")
                if kind in MARKS:
                    self.text(key, MARKS[kind])
                    if kind in PORTS and mark.get("fill") != PORTS[kind]:
                        self.errors.append(f"{kind} 端口图例颜色不符")
                    continue
                if min(coord(mark, "width", "height")) <= 0 or invisible(
                    mark.get("fill")
                ):
                    self.errors.append(f"{kind} 图例不可见")
                if (
                    kind in PALETTE
                    and (mark.get("fill"), mark.get("stroke")) != PALETTE[kind]
                ):
                    self.errors.append(f"{kind} 模块图例颜色不符")
                if kind in SIGNALS and (
                    mark.get("fill") != SIGNALS[kind]
                    or float(mark.get("height")) != line_width(kind)
                ):
                    self.errors.append(f"{kind} 导线图例颜色或线宽不符")
        self.require("sample-dot", "rect")
        if self.view["pages"] > 1:
            self.text("key-pages", PAGES)

    def validate(self):
        body = self.require("drawing", "g")
        if not re.fullmatch(r"translate\(-?\d+ -?\d+\)", body.get("transform", "")):
            raise ValueError("工程图主体须使用统一的平移坐标系")
        members = set(body.iter())
        for el in self.root.iter():
            tag = svg_check.local(el.tag)
            key = el.get("id")
            if el is not body and "transform" in el.attrib:
                raise ValueError(f"{key} 使用额外变换，无法核对实际落点")
            if (
                tag
                not in {
                    "svg",
                    "g",
                    "rect",
                    "text",
                    "tspan",
                    "line",
                    "path",
                    "circle",
                    "polygon",
                    "title",
                }
                or any(
                    attr in el.attrib
                    for attr in ("style", "display", "visibility", "clip-path", "mask")
                )
                or any(
                    float(el.get(attr, "1")) != 1
                    for attr in ("opacity", "fill-opacity", "stroke-opacity")
                )
            ):
                raise ValueError(f"不支持或可能不可见的工程图元素 {key or tag}")
            if (
                tag == "path"
                and (
                    el.get("data-role") != "wire"
                    or float(el.get("stroke-width", 1)) <= 0
                    or invisible(el.get("stroke"))
                )
                or tag in ("text", "tspan")
                and (
                    invisible(el.get("fill", "black"))
                    or float(el.get("font-size", 14)) <= 0
                )
                or tag == "polygon"
                and invisible(el.get("fill"))
                or tag == "line"
                and (
                    invisible(el.get("stroke")) or float(el.get("stroke-width", 1)) <= 0
                )
                or tag == "circle"
                and (
                    float(el.get("r", 0)) <= 0
                    or (
                        el.get("data-direction") not in ("?", "io")
                        and invisible(el.get("fill"))
                    )
                )
            ):
                raise ValueError(f"导线或文字不可见，或无法识别 {key}")
            if tag in ("circle", "line", "polygon", "path") and el not in members:
                raise ValueError(f"{key} 不在导线和端口坐标系中")
        check_occlusion(self.root, body)
        if (
            self.root.get("data-mode") != "design"
            or self.root.get("data-scope") != self.view["scope"]
        ):
            self.errors.append("作用域标识不符")
        self.legend()
        self.text("scope", self.view["scope"])
        count = sum(n["kind"] == "instance" for n in self.view["nodes"])
        self.text("count", f"Instances  {count}   /   Nets  {len(self.view['nets'])}")
        pending = len(self.view["issues"])
        self.text(
            "source", f"Pending checks  {pending}" if pending else self.view["source"]
        )
        config = "   /   ".join(
            [
                self.view["module"],
                *self.view["params"],
                *("-D " + d for d in self.view["config"]["defines"]),
                *(
                    f"interface {i['type']} {i['name']}"
                    for i in self.view["interfaces"]
                ),
            ]
        )
        visible = "".join(
            "".join(e.itertext())
            for key, e in self.ids.items()
            if key.startswith("config-")
        )
        if visible != config:
            self.errors.append("图纸上的模块类型、参数或宏配置不符")
        for attr, expected in [
            ("data-node-id", [n["id"] for n in self.view["nodes"]]),
            ("data-pin-id", [p["id"] for n in self.view["nodes"] for p in n["pins"]]),
        ]:
            if Counter(e.get(attr) for e in members if attr in e.attrib) != Counter(
                expected
            ):
                self.errors.append(f"标识 {attr} 有遗漏、重复或多余项")
        self.text("sheet", f"{self.view['page']:02d} / {self.view['pages']:02d}")
        expected = {n["id"] for n in self.view["nodes"]}
        actual = {e.get("id") for e in members if e.get("data-role") == "module"}
        if expected != actual:
            self.errors.append(f"模块框不符：{sorted((expected ^ actual), key=str)}")
        for node in self.view["nodes"]:
            self.block(node, members)
        expected_pins = set(self.pins)
        if {
            el.get("data-pin-id") for el in members if "data-pin-id" in el.attrib
        } != expected_pins:
            self.errors.append("端口集合与设计视图不符")
        if self.stubs != {el for el in members if svg_check.local(el.tag) == "line"}:
            self.errors.append("存在没有对应网络标号的额外直线")
        self.wires(body)

    def block(self, node, members):
        k = node["id"]
        box = self.require(k, "rect")
        group = self.require("group-" + k, "g")
        if box.get("stroke") != PALETTE[node["kind"]][1]:
            self.errors.append(f"{k} 模块边框颜色与图例不符")
        if box not in group or group not in members or group.get("data-node-id") != k:
            raise ValueError(f"模块 {k} 不在预期位置")
        for field in ("name", "type"):
            self.text(field + "-" + k, node[field], k)
        for i, param in enumerate(node["params"]):
            self.text(f"param-{k}-{i}", param, k)
        if node["kind"] == "instance" and node["source"]:
            self.text("src-" + k, node["source"], k)
        if node["child_page"]:
            self.text("child-" + k, f"p.{node['child_page']}", k)
        elif "child-" + k in self.ids:
            self.errors.append(f"{k} 存在意外的跨页引用")
        x, y = coord(box)
        w, h = coord(box, "width", "height")
        for p in node["pins"]:
            pid = p["id"]
            ident = node["name"] + "." + p["name"]
            pg = self.require("pin-" + pid, "g")
            dot = self.require(pid, "circle")
            if (
                pg not in group
                or dot not in pg
                or pg.get("data-pin-id") != pid
                or pg.get("data-net-id") != (p["net"] or "")
                or dot.get("data-direction") != p["dir"]
            ):
                self.errors.append(f"{ident} 的端口归属、方向或网络不符")
            color = pin_color(p)
            if dot.get("stroke") != color or any(
                a.get("fill") != color for a in only(pg, "polygon")
            ):
                self.errors.append(f"{ident} 端口颜色与图例不符")
            px, py = coord(dot, "cx", "cy")
            sign = 1 if p["dir"] == "out" else -1
            if (
                px != (x + w if sign == 1 else x)
                or not y < py < y + h
                or (px, py) in self.points
            ):
                self.errors.append(f"{ident} 未落在预期端口位置")
            self.pins[pid] = p
            self.points[px, py] = pid
            if p["dir"] in ("in", "out"):
                arrows = only(pg, "polygon")
                if len(arrows) != 1 or coord_arrow(arrows[0]) != (px, py):
                    self.errors.append(f"{ident} 的箭头或方向不符")
            elif only(pg, "polygon"):
                self.errors.append(f"{ident} 不能标为单向")
            tx, ty = self.text("port-" + pid, port_text(p), k)
            if abs(ty - py) > 8 or not 0 < (px - tx) * sign <= 24:
                self.errors.append(f"{ident} 名称与端口错位")
            if p["label"] != p["name"]:
                bx, by = self.text("binding-" + pid, p["label"], k)
                if abs(by - py) > 18 or abs(tx - bx) > 1:
                    self.errors.append(f"{ident} 绑定标签错位")
            elif "binding-" + pid in self.ids:
                self.errors.append(f"{ident} 多余的绑定标签")
            if "tag-" + pid in self.ids:
                if p["net"] is None:
                    raise ValueError(f"{ident} 不能使用网络标号")
                self.labels.add(pid)
                ax, ay = self.text("tag-" + pid, p["net"].upper())
                stubs = only(pg, "line")
                if (
                    any(line.get("stroke") != color for line in stubs)
                    or self.ids["tag-" + pid].get("fill") != color
                ):
                    self.errors.append(f"{ident} 网络标号颜色与图例不符")
                self.stubs.update(stubs)
                if (
                    len(stubs) != 1
                    or coord(stubs[0], "x1", "y1") != (px, py)
                    or coord(stubs[0], "x2", "y2") != (px + 14 * sign, py)
                    or abs(ay - py) > 8
                    or ax != px + 36 * sign
                ):
                    self.errors.append(f"{ident} 的网络标号或引出线错位")

    def wires(self, body):
        junctions = defaultdict(set)
        for el in body.iter():
            if svg_check.local(el.tag) != "circle":
                continue
            key = el.get("id")
            if key in self.pins:
                continue
            pt = coord(el, "cx", "cy")
            wid = el.get("data-net-id")
            if (
                not key
                or wid not in self.nets
                or pt in self.points
                or float(el.attrib["r"]) <= 0
            ):
                raise ValueError(f"连接点 {key} 不明确")
            self.points[pt] = key
            junctions[wid].add(key)

        drivers = {
            p["net"]: signal_kind(p)
            for p in self.pins.values()
            if p["dir"] == "out" and p["net"]
        }
        links = defaultdict(lambda: defaultdict(set))
        tracks = defaultdict(list)
        markers = defaultdict(list)
        for point, name in self.points.items():
            for axis in (0, 1):
                markers[axis, point[axis]].append((point[1 - axis], name))
        for el in body.iter():
            if svg_check.local(el.tag) != "path":
                continue
            key = el.get("id")
            wid = el.get("data-net-id")
            paths = svg_check.route_points(el)
            if (
                wid not in self.nets
                or len(paths) != 1
                or len(paths[0]) < 2
                or any(
                    (x == u) == (y == v)
                    for (x, y), (u, v) in zip(paths[0], paths[0][1:])
                )
            ):
                self.errors.append(f"导线 {key} 不是可核对的正交折线")
                continue
            kind = drivers.get(wid)
            if kind and (
                el.get("stroke") != SIGNALS[kind]
                or float(el.get("stroke-width", 1)) != line_width(kind)
            ):
                self.errors.append(f"{key} 导线颜色或线宽与图例不符")
            pts = paths[0]
            for u, v in zip(pts, pts[1:]):
                axis = int(u[1] == v[1])
                track = (axis, u[axis])
                lo, hi = sorted((u[1 - axis], v[1 - axis]))
                for pos, marker in markers[track]:
                    if lo <= pos <= hi and marker not in (
                        el.get("data-from"),
                        el.get("data-to"),
                    ):
                        self.errors.append(f"{key} 穿过额外的端口或连接点 {marker}")
                tracks[track].append((lo, hi, key))
            # 从真实坐标反查两端。不同网络的线在中途交叉不产生连接。
            a, b = self.points.get(pts[0]), self.points.get(pts[-1])
            if not a or not b or a != el.get("data-from") or b != el.get("data-to"):
                self.errors.append(f"{key} 落点不符，实际为 {a} → {b}")
                continue
            if (a in self.pins and self.pins[a]["dir"] != "out") or (
                b in self.pins and self.pins[b]["dir"] != "in"
            ):
                self.errors.append(f"{key} 信号方向错误")
            graph = links[wid]
            if a == b or b in graph[a]:
                self.errors.append(f"{key} 重复或自连")
            graph[a].add(b)
            graph[b].add(a)

        for segments in tracks.values():
            segments.sort(key=lambda seg: seg[0])
            for (_, end, k), (start, _, other) in zip(segments, segments[1:]):
                if end > start:
                    self.errors.append(f"导线 {k} 与 {other} 存在重叠线段")
        for wid, net in self.nets.items():
            graph = links[wid]
            pins = set(net["pins"])
            labels = pins & self.labels
            if net.get("peers"):
                expected_ref = (
                    wid.upper() + "   →   " + ", ".join(f"p.{p}" for p in net["peers"])
                )
                actual_ref = "".join(
                    "".join(e.itertext())
                    for k, e in self.ids.items()
                    if k.startswith(f"cross-{wid}-")
                )
                if expected_ref != actual_ref or labels != pins:
                    self.errors.append(f"{wid} 跨页引用或端口标号错误")
            if labels and labels == pins and not graph and not junctions[wid]:
                continue
            expected = pins | junctions[wid]
            seen = set()
            stack = list(graph)[:1]
            while stack:
                now = stack.pop()
                if now not in seen:
                    seen.add(now)
                    stack.extend(graph[now])
            if (
                labels
                or seen != expected
                or set(graph) != expected
                or any(len(graph[p]) != 1 for p in pins)
                or any(len(graph[j]) < 3 for j in junctions[wid])
                or sum(map(len, graph.values())) != 2 * (len(seen) - 1)
            ):
                self.errors.append(f"{net['name']} 连接不完整或扇出有误")


def coord_arrow(arrow):
    pts = [tuple(map(float, p.split(","))) for p in arrow.get("points", "").split()]
    if len(pts) != 3:
        return None
    (left, t), (x, y), (r, b) = pts
    if not (left == r < x and t < y < b):
        return None
    return ((left + x - 1) / 2, y)


def check(view, svg, bbox=True):
    errors, warnings, info = [], [], []
    args = SimpleNamespace(
        svg=svg,
        design=True,
        english_only=False,
        warn_instance_names=False,
        bbox_check=bbox,
    )
    try:
        svg_check.inspect(args, errors, warnings, info)
        if not errors:
            Drawing(ET.parse(svg).getroot(), view, errors).validate()
    except (
        ValueError,
        KeyError,
        LookupError,
        TypeError,
        OSError,
        subprocess.TimeoutExpired,
        ET.ParseError,
    ) as exc:
        errors.append(str(exc))
    if not bbox:
        info.append("未执行 Inkscape 边界检查")
    issues = list(dict.fromkeys(view["issues"] + warnings + info))
    return dict(
        scope=view["scope"],
        instances=sum(n["kind"] == "instance" for n in view["nodes"]),
        nets=len(view["nets"]),
        status="failed" if errors else "partial" if issues else "verified",
        errors=errors,
        warnings=issues,
    )


def inventory(raw, view):
    """按声明重新点数，逐项核对绑定。接口按形参计数，成员仍在图上逐个核对。"""
    key = resolve(raw, view["scope"])
    mod = raw["modules"][key]
    instances = {
        i["instance_name"]: i
        for i in mod["instances"]
        if raw["modules"].get(i["module_type"], {}).get("kind") != "IFACE"
    }
    actual = {n["name"]: n for n in view["nodes"] if n["kind"] == "instance"}
    drawn = [n["name"] for n in view["nodes"] if n["kind"] == "instance"]
    wanted = list(instances)
    if Counter(drawn) != Counter(wanted):
        raise ValueError(
            f"实例清单不符，缺少 {list((Counter(wanted) - Counter(drawn)).elements())}，多出 {list((Counter(drawn) - Counter(wanted)).elements())}"
        )
    nets = {w["id"]: w for w in view["nets"]}
    counts = Counter()
    for name, inst in instances.items():
        child = raw["modules"].get(inst["module_type"])
        node = actual[name]
        if node["type"] != inst["orig_module_type"]:
            raise ValueError(f"{name} 的模块类型不符")
        if not child:
            counts["unknown"] += len(node["pins"])
            continue
        bindings = {p["port"]: p for p in inst["pins"]}
        pins = {p["name"]: p for p in node["pins"]}
        for decl in child["ports"]:
            port = decl["name"]
            binding = bindings.get(port, {})
            kind = binding.get("kind", "unknown")
            label = "NC" if kind == "unconnected" else binding.get("raw_expr") or "?"
            p = pins.get(port)
            if not p or p["label"] != label or p["width"] != decl["width_bits"]:
                raise ValueError(f"{name}.{port} 的标签或位宽与声明不符")
            if kind == "net":
                wire = nets.get(p["net"])
                if not wire or wire["name"] != label or p["id"] not in wire["pins"]:
                    raise ValueError(f"{name}.{port} 的实际网络与绑定 {label} 不符")
            counts[{"unconnected": "nc", "unknown": "unknown"}.get(kind, "bound")] += 1
        for port, decl in child["interface_ports"].items():
            binding = bindings.get(port, {})
            role = decl["interface"]
            base = binding.get("raw_expr")
            if role["complete"] and base:
                for field in role["members"]:
                    pin = pins.get(port + "." + field)
                    if not pin or pin["label"] != base + "." + field:
                        raise ValueError(f"{name}.{port}.{field} 的接口成员绑定不符")
                counts["bound"] += 1
            else:
                counts["unknown"] += 1
    boundary = Counter(
        p["name"] for n in view["nodes"] if n["kind"] == "boundary" for p in n["pins"]
    )
    if any(boundary[p["name"]] != 1 for p in mod["ports"]):
        raise ValueError("模块边界与端口声明不符")
    return {
        "boundary_ports": len(mod["ports"]) + len(mod["interface_ports"]),
        "endpoints": dict(
            total=sum(counts.values()),
            bound=counts["bound"],
            nc=counts["nc"],
            unknown=counts["unknown"],
        ),
    }


def audit(raw, view, svg, bbox=True):
    summary = inventory(raw, view)
    expected = build_view(raw, view["scope"])
    if view != expected:
        raise ValueError("设计视图与完整硬件 IR 不符，请核实配置、实例及端口绑定")
    result = check(expected, svg, bbox)
    result.update(summary)
    result["config"] = expected["config"]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("ir", "view", "svg"):
        parser.add_argument("--" + arg, type=Path, required=True)
    parser.add_argument(
        "--skip-bbox",
        action="store_true",
        help="跳过 Inkscape 校样，只能给出部分核对结论",
    )
    parser.add_argument("--strict", action="store_true", help="部分核对也返回非零")
    args = parser.parse_args()
    try:
        result = audit(
            read_json(args.ir), read_json(args.view), args.svg, not args.skip_bbox
        )
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        result = dict(status="failed", errors=[str(exc)], warnings=[])
    print(json.dumps(result, ensure_ascii=False))
    return int(
        result["status"] == "failed" or (args.strict and result["status"] != "verified")
    )


if __name__ == "__main__":
    raise SystemExit(main())
