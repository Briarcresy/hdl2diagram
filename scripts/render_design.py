#!/usr/bin/env python3
"""将单层设计视图绘制为可搜索、可编辑的 SVG 互联图。"""

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

if __package__:
    from .hdl2diagram.design_layout import layout, lines, port_text, side, signal_kind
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
    from .design_view import create_file, read_json
else:
    from hdl2diagram.design_layout import layout, lines, port_text, side, signal_kind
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
    from design_view import create_file, read_json


INK = "#122b46"
SLATE = "#415c75"
BORDER = "#9db2c4"
PAPER = "#ffffff"


def put(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


def text(
    parent,
    key,
    value,
    x,
    y,
    size=14,
    color=INK,
    bold=False,
    anchor="start",
    owner=None,
    wrap=False,
):
    t = put(
        parent,
        "text",
        id=key,
        x=x,
        y=y,
        fill=color,
        font_size=size,
        font_weight="bold" if bold else "normal",
        text_anchor=anchor,
    )
    if owner:
        t.set("data-box", owner)
    parts = lines(value) if wrap else [value]
    if len(parts) == 1:
        t.text = value
    else:
        for i, part in enumerate(parts):
            put(t, "tspan", x=x, y=y + i * 20).text = part
    return y + 20 * len(parts)


def block_svg(parent, b, labels):
    node = b.node
    x, y, w, h = b.x, b.y, b.width, b.height
    key = node["id"]
    light, dark = PALETTE[node["kind"]]
    g = put(parent, "g", id="group-" + key, data_node_id=key)
    put(g, "title").text = node["source"]
    put(
        g,
        "rect",
        id=key,
        data_role="module",
        x=x,
        y=y,
        width=w,
        height=h,
        rx=6,
        fill=PAPER,
        stroke=dark,
        stroke_width=1.6,
    )
    put(g, "rect", x=x + 1, y=y + 1, width=w - 2, height=b.head - 1, rx=5, fill=light)
    put(g, "rect", x=x, y=y + 8, width=4, height=b.head - 16, fill=dark)
    text(g, "name-" + key, node["name"], x + 16, y + 26, 16, INK, True, owner=key)
    if node["child_page"]:
        text(
            g,
            "child-" + key,
            f"p.{node['child_page']}",
            x + w - 14,
            y + 26,
            13,
            dark,
            True,
            "end",
            key,
        )
    line_y = text(
        g,
        "type-" + key,
        node["type"],
        x + 16,
        y + 47,
        14,
        dark,
        True,
        owner=key,
        wrap=True,
    )
    for i, param in enumerate(node["params"]):
        line_y = text(
            g,
            f"param-{key}-{i}",
            param,
            x + 16,
            line_y,
            13,
            SLATE,
            owner=key,
            wrap=True,
        )
    if node["kind"] == "instance" and node["source"]:
        text(
            g,
            "src-" + key,
            node["source"],
            x + 16,
            line_y,
            13,
            SLATE,
            owner=key,
            wrap=True,
        )
    for p in node["pins"]:
        px, py = b.anchor(p)
        sign = 1 if side(p) else -1
        align = "end" if sign == 1 else "start"
        tx = px - 16 * sign
        pid = p["id"]
        color = pin_color(p)
        pg = put(g, "g", id="pin-" + pid, data_pin_id=pid, data_net_id=p["net"] or "")
        put(pg, "title").text = p["source"] or node["source"]
        # 即使信号名与端口同名，也保留一个可独立定位的可见端口名。
        second = p["label"] != p["name"]
        text(
            pg,
            "port-" + pid,
            port_text(p),
            tx,
            py + (-3 if second else 5),
            14,
            INK,
            False,
            align,
            key,
        )
        if second:
            text(
                pg,
                "binding-" + pid,
                p["label"],
                tx,
                py + 14,
                13,
                color,
                False,
                align,
                key,
                wrap=True,
            )
        if pid in labels:
            badge = p["net"].upper()
            put(
                pg,
                "line",
                x1=px,
                y1=py,
                x2=px + sign * 14,
                y2=py,
                stroke=color,
                stroke_width=1.6,
            )
            put(
                pg,
                "rect",
                x=px + (14 if sign == 1 else -58),
                y=py - 10,
                width=44,
                height=20,
                fill="#f0f5fa",
                stroke=BORDER,
                rx=4,
            )
            text(
                pg,
                "tag-" + pid,
                badge,
                px + sign * 36,
                py + 4,
                12,
                color,
                True,
                "middle",
            )
        # 锚点位于框边。三角指向信号流向，双向和未知端口不猜方向。
        if p["dir"] in ("out", "in"):
            put(
                pg,
                "polygon",
                points=f"{px - 4},{py - 5} {px + 5},{py} {px - 4},{py + 5}",
                fill=color,
            )
        put(
            pg,
            "circle",
            id=pid,
            cx=px,
            cy=py,
            r=2.5,
            fill=color if p["dir"] in ("in", "out") else PAPER,
            stroke=color,
            stroke_width=0.8,
            data_direction=p["dir"],
        )


def traces(parent, drawing):
    """只在真实分支处设连接点，其余直角拐弯压缩到同一路径中。"""
    anchors = {
        b.anchor(p): p for b in drawing["blocks"].values() for p in b.node["pins"]
    }
    for wire, tree in drawing["routes"].items():
        tips = [anchors[k] for k in tree if k in anchors]
        src = next(p for p in tips if p["dir"] == "out")
        kind = signal_kind(src)
        color = SIGNALS[kind]
        group = put(parent, "g", id="net-" + wire, data_net_id=wire)
        ends = {pt: p["id"] for pt in tree if (p := anchors.get(pt))}
        for (x, y), links in tree.items():
            if len(links) > 2:
                key = f"junction-{wire}-{len(ends)}"
                ends[x, y] = key
                put(
                    group,
                    "circle",
                    id=key,
                    cx=x,
                    cy=y,
                    r=3,
                    fill=color,
                    data_net_id=wire,
                )
        start = next(k for k in tree if ends.get(k) == src["id"])
        stack = [(start, None)]
        idx = 0
        while stack:
            a, prev = stack.pop()
            for b in tree[a]:
                if b == prev:
                    continue
                points = [a, b]
                while points[-1] not in ends:
                    points.append(next(u for u in tree[points[-1]] if u != points[-2]))
                dest = points[-1]
                stack.append((dest, points[-2]))
                path = "M " + " L ".join(f"{x} {y}" for x, y in points)
                idx += 1
                put(
                    group,
                    "path",
                    id=f"route-{wire}-{idx}",
                    d=path,
                    fill="none",
                    stroke=color,
                    stroke_width=line_width(kind),
                    stroke_linejoin="round",
                    data_role="wire",
                    data_net_id=wire,
                    data_from=ends[a],
                    data_to=ends[dest],
                )


def legend(root, width, top, columns, paged):
    # 示例只用矩形和文字，避免将图例误计为实际端口、连接点或导线。
    group = put(root, "g", id="legend")
    put(group, "rect", x=36, y=top, width=width - 72, height=1, fill=BORDER)
    span = (width - 72) // columns
    for i, (title, entries) in enumerate(GROUPS.items()):
        row, col = divmod(i, columns)
        x0, y = 36 + col * span, top + 27 + row * 32
        text(group, "legend-" + title.lower(), title.upper(), x0, y, 13, INK, True)
        for j, (kind, label) in enumerate(entries.items()):
            x = x0 + 96 + j * ((span - 96) // len(entries))
            key = "sample-" + kind
            if kind in PALETTE:
                light, dark = PALETTE[kind]
                put(
                    group,
                    "rect",
                    id=key,
                    x=x - 12,
                    y=y - 12,
                    width=24,
                    height=14,
                    fill=light,
                    stroke=dark,
                    stroke_width=1.5,
                    rx=2,
                )
                put(group, "rect", x=x - 12, y=y - 10, width=3, height=10, fill=dark)
            elif kind in SIGNALS:
                h = line_width(kind)
                put(
                    group,
                    "rect",
                    id=key,
                    x=x - 13,
                    y=y - 5 - h / 2,
                    width=26,
                    height=h,
                    fill=SIGNALS[kind],
                )
            elif kind in MARKS:
                if kind == "net":
                    put(
                        group,
                        "rect",
                        x=x - 14,
                        y=y - 15,
                        width=28,
                        height=20,
                        rx=4,
                        fill="#f0f5fa",
                        stroke=BORDER,
                    )
                text(
                    group,
                    key,
                    MARKS[kind],
                    x,
                    y,
                    16 if kind == "io" else 13,
                    PORTS.get(kind, SLATE),
                    True,
                    "middle",
                )
            else:
                put(
                    group,
                    "rect",
                    id=key,
                    x=x - 13,
                    y=y - 6,
                    width=26,
                    height=2,
                    fill=SLATE,
                )
                put(group, "rect", x=x - 1, y=y - 14, width=2, height=18, fill=SLATE)
                if kind == "junction":
                    put(
                        group,
                        "rect",
                        id="sample-dot",
                        x=x - 4,
                        y=y - 9,
                        width=8,
                        height=8,
                        rx=4,
                        fill=SLATE,
                    )
            text(group, "key-" + kind, label, x + 24, y, 13, SLATE)
    if paged:
        text(group, "key-pages", PAGES, 36, y + 34, 13, SLATE)


def render(view, fixed=(), lang="en"):
    if not isinstance(fixed, (list, tuple)) or not all(
        isinstance(group, list) and all(isinstance(name, str) for name in group)
        for group in fixed
    ):
        raise ValueError("列布局须为实例名组成的二维数组")
    drawing = layout(view, fixed)
    title = view["scope"]
    defs = ["-D " + d for d in view["config"]["defines"]]
    interfaces = [f"interface {i['type']} {i['name']}" for i in view["interfaces"]]
    details = "   /   ".join([view["module"], *view["params"], *defs, *interfaces])
    width = max(
        960, drawing["width"], len(title) * 16 + 330, len(view["source"]) * 8 + 660
    )
    config = lines(details, (width - 72) // 9)
    top = 104 + 20 * len(config)
    cross = [n for n in view["nets"] if n.get("peers")]
    columns = max(1, (width - 72) // 340)
    cell = (width - 72) // columns
    crossrefs = []
    cy = top + drawing["height"] + 50
    for first in range(0, len(cross), columns):
        row = cross[first : first + columns]
        nlines = 1
        for col, net in enumerate(row):
            msg = (
                net["id"].upper()
                + "   →   "
                + ", ".join(f"p.{p}" for p in net["peers"])
            )
            items = lines(msg, (cell - 16) // 8)
            nlines = max(nlines, len(items))
            for idx, part in enumerate(items):
                crossrefs.append((net["id"], idx, part, 36 + col * cell, cy + idx * 20))
        cy += nlines * 20 + 4
    footer = (cy if cross else top + drawing["height"]) + 10
    legend_columns = 2 if width >= 1850 else 1
    height = footer + 32 * (len(GROUPS) // legend_columns) + 52
    root = ET.Element(
        "svg",
        {
            "xmlns": "http://www.w3.org/2000/svg",
            "viewBox": f"0 0 {width} {height}",
            "width": str(width),
            "height": str(height),
            "font-family": "DejaVu Sans Mono, monospace",
            "data-scope": title,
            "data-mode": "design",
        },
    )
    put(root, "rect", x=0, y=0, width=width, height=height, fill=PAPER)
    put(root, "rect", x=0, y=0, width=width, height=5, fill=INK)
    text(root, "section", "RTL   /   INTERCONNECT", 36, 34, 13, "#195c9b", True)
    text(root, "scope", title, 34, 68, 25, INK, True)
    for i, part in enumerate(config):
        text(root, f"config-{i}", part, 36, 94 + i * 20, 13, SLATE)
    text(
        root,
        "sheet",
        f"{view['page']:02d} / {view['pages']:02d}",
        width - 36,
        37,
        16,
        INK,
        True,
        "end",
    )
    count = sum(n["kind"] == "instance" for n in view["nodes"])
    text(
        root,
        "count",
        f"Instances  {count}   /   Nets  {len(view['nets'])}",
        width - 36,
        67,
        13,
        SLATE,
        anchor="end",
    )
    put(root, "rect", x=36, y=top - 11, width=width - 72, height=1, fill=BORDER)
    body = put(
        root,
        "g",
        id="drawing",
        transform=f"translate({(width - drawing['width']) // 2} {top})",
    )
    traces(body, drawing)
    for b in drawing["blocks"].values():
        block_svg(body, b, drawing["labels"])
    if not drawing["blocks"]:
        text(
            body,
            "empty",
            "No ports or child instances",
            drawing["width"] // 2,
            70,
            anchor="middle",
        )
    if cross:
        text(
            root,
            "cross-title",
            "CROSS-SHEET NETS    /    See index.md for ports",
            36,
            top + drawing["height"] + 22,
            13,
            INK,
            True,
        )
        for key, idx, part, x, y in crossrefs:
            text(root, f"cross-{key}-{idx}", part, x, y, 13, SLATE)
    legend(root, width, footer, legend_columns, view["pages"] > 1)
    issue_count = len(view["issues"])
    foot = f"Pending checks  {issue_count}" if issue_count else view["source"]
    text(
        root,
        "source",
        foot,
        width - 36,
        height - 23,
        13,
        "#a44915" if issue_count else SLATE,
        anchor="end",
    )
    root.set("lang", lang)
    if lang == "zh":
        labels = chinese_labels(view)
        for el in root.iter():
            if el.get("id") in labels:
                el.text = labels[el.get("id")]
    return ET.tostring(root, encoding="unicode") + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--columns",
        type=json.loads,
        default=[],
        help='从左至右固定部分实例位置，如 \'[["u_in"],["u_out"]]\'',
    )
    parser.add_argument("--lang", choices=("en", "zh"), default="en")
    parser.add_argument("--view", required=True, type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        create_file(args.output, render(read_json(args.view), args.columns, args.lang))
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as e:
        parser.error(str(e))


if __name__ == "__main__":
    main()
