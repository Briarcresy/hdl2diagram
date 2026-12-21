#!/usr/bin/env python3
"""纯矢量正交 SVG 架构图渲染引擎（精修出版版）。

融合 SCARF 的低饱和度学术配色与 HybridDNN 的并排放大钻取（Side-by-Side Zoom-In）画法，
直接输出跨渲染器（浏览器 / Inkscape / PDF / LibreOffice）高保真兼容的矢量 SVG 与旁表映射。
图内文本严格使用英文，不含中文与顶部主标题；代码注释与终端提示使用简体中文。
"""

from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from routing import Router, bounds, intersects, rounded_ortho_path
from parse_verilog import compute_canonical_digest

# 低饱和度学术功能配色：(基础填充色, 专属边框色, 图例英文名)
PALETTE: dict[str, tuple[str, str, str]] = {
    "compute": ("#DCEBFA", "#3B6E9C", "Compute"),
    "storage": ("#E3F2DC", "#467A59", "Storage"),
    "control": ("#FCE6D8", "#A85D34", "Control"),
    "io": ("#ECE5F8", "#65528F", "IO / Peripheral"),
    "interconnect": ("#E6EBF1", "#4B5968", "Interconnect"),
    "zoom": ("#FFF0C2", "#B4690E", "Zoom-In"),
    "default": ("#F4F7FA", "#526273", "Module"),
}

# 模块卡片微渐变与顶部强调条：(顶部渐变色, 底部渐变色, 顶部强调条色)
CARD_THEMES: dict[str, tuple[str, str, str]] = {
    "compute": ("#EBF4FE", "#D3E5F8", "#4A82B5"),
    "storage": ("#EEF8E9", "#D7ECCF", "#568F6B"),
    "control": ("#FEF1E8", "#FADAC6", "#C27042"),
    "io": ("#F5F0FC", "#E3DAF5", "#7A64AB"),
    "interconnect": ("#F3F6F9", "#DFE6EE", "#64748B"),
    "zoom": ("#FFF9E6", "#FCE6AC", "#D48117"),
    "default": ("#FAFBFD", "#EDF2F7", "#64748B"),
}

PANEL_FILL_MAIN = "#F3F6F9"
PANEL_FILL_EXPAND = "#FEF9EC"
PANEL_STROKE_MAIN = "#334155"
PANEL_STROKE_EXPAND = "#8F611B"

DATA_COLOR = "#1E293B"
READY_COLOR = "#0E7490"
CTRL_COLOR = "#6D28D9"
BIDIR_COLOR = "#1D4ED8"
ZOOM_COLOR = "#B91C1C"

COLORS = {
    "data": DATA_COLOR,
    "bus": DATA_COLOR,
    "ready": READY_COLOR,
    "ctrl": CTRL_COLOR,
    "bidir": BIDIR_COLOR,
}
FONT_SERIF = 'Georgia, "FreeSerif", "DejaVu Serif", serif'
FONT_SANS = '"Liberation Sans", "Arimo", Arial, "DejaVu Sans", sans-serif'
FONT_MONO = '"Cascadia Mono", Consolas, "Liberation Mono", "DejaVu Sans Mono", monospace'

RE_NON_ASCII = re.compile(r"[^\x20-\x7E]")
RE_CONTROL = re.compile(
    r"(^|_)(clk|clock|rst|reset|en|enable|ctrl|sel|start|done|req|ack|we|re|cs)n?(_|$|\d)",
    re.I,
)
RE_READY = re.compile(r"(^|_)(ready|rdy|backpressure|r\d*)($|_)", re.I)
RE_VALID = re.compile(r"(^|_)(valid|vld|v\d*)($|_)", re.I)


def esc(value: Any) -> str:
    """转义 SVG XML 文本。"""
    return html.escape(str(value), quote=True)


def clean_en(text: Any, fallback: str = "") -> str:
    """确保图内文本仅包含可读英文 ASCII 字符，不含中文。"""
    fallback = RE_NON_ASCII.sub("", str(fallback))
    if not text:
        return fallback
    s = str(text).replace("·", "-").replace("—", "-").replace("–", "-")
    s = RE_NON_ASCII.sub("", s)
    s = re.sub(r"\s+", " ", s).strip(" -_/|")
    return s if s else fallback


def is_ready_net(net: str) -> bool:
    return bool(RE_READY.search(net))


def is_valid_net(net: str) -> bool:
    return bool(RE_VALID.search(net))


def is_control_net(net: str) -> bool:
    if is_ready_net(net) or is_valid_net(net):
        return False
    return bool(RE_CONTROL.search(net))


def validate(raw: dict[str, Any], annotations: dict[str, Any]):
    """前置防幻觉校验：摘要、边存在性、唯一归属、总线同向同端点与分组去重。"""
    if raw["raw_digest"] != compute_canonical_digest(raw):
        raise ValueError("原始事实层摘要校验失败")
    if annotations.get("raw_digest") != raw["raw_digest"]:
        raise ValueError("标注的 raw_digest 与原始数据不一致")
    indices: dict[str, dict[str, Any]] = {}
    for scope, data in raw["scopes"].items():
        indices[scope] = {e["id"]: e for e in data["edges"]}
        if len(indices[scope]) != len(data["edges"]):
            raise ValueError(f"{scope} 存在重复边编号")
    owners: dict[tuple[str, str], tuple[str, dict[str, Any]]] = {}
    for field_name in ("global_signals", "bus_groups"):
        for group in annotations.get(field_name, []):
            scope = group["scope"]
            ids = group["edge_ids"]
            if not isinstance(ids, list) or not ids:
                raise ValueError("边编号必须为非空列表")
            pairs = set()
            for eid in ids:
                key = (scope, eid)
                if eid not in indices.get(scope, {}):
                    raise ValueError(f"{scope} 中不存在边 {eid}")
                if key in owners:
                    raise ValueError(f"边 {eid} 重复归属")
                owners[key] = (field_name, group)
                edge = indices[scope][eid]
                if field_name == "global_signals" and edge["net"] != group["net"]:
                    raise ValueError(f"全局信号与边 {eid} 的线网不一致")
                pairs.add((edge["from"]["instance"], edge["to"]["instance"], edge["direction"]))
            if field_name == "bus_groups" and len(pairs) != 1:
                raise ValueError(f"总线成员端点或方向不一致 {ids}")
    membership: dict[tuple[str, str], int] = {}
    for index, group in enumerate(annotations.get("groups", [])):
        scope = group["scope"]
        for name in group["members"]:
            if name not in raw["scopes"][scope]["nodes"] or name == scope:
                raise ValueError(f"{scope} 内无实例 {name}")
            if (scope, name) in membership:
                raise ValueError(f"实例 {name} 重复分组")
            membership[(scope, name)] = index
    for eid in annotations.get("edge_labels", {}):
        if not any(eid in edges for edges in indices.values()) or any(key[1] == eid for key in owners):
            raise ValueError(f"直画标签引用了未知、已折叠或隐藏的边 {eid}")
    for name in annotations.get("layouts", {}):
        if name not in indices:
            raise ValueError(f"布局引用了未知作用域 {name}")
    return indices, owners, membership


@dataclass
class Box:
    instance: str
    module: str
    category: str
    subtitle: str
    highlighted: bool
    x: int = 0
    y: int = 0
    w: int = 15
    h: int = 8

    @property
    def cx(self) -> float:
        return self.x + self.w / 2.0

    @property
    def cy(self) -> float:
        return self.y + self.h / 2.0

    @property
    def right(self) -> int:
        return self.x + self.w

    @property
    def bottom(self) -> int:
        return self.y + self.h


@dataclass
class RenderEdge:
    eid: str
    raw_edge_ids: list[str]
    scope: str
    kind: str
    style_kind: str
    label: str
    width_label: str
    from_ep: dict[str, Any]
    to_ep: dict[str, Any]
    bidirectional: bool


@dataclass
class PanelLayout:
    scope: str
    fill: str
    boxes: dict[str, Box]
    edges: list[RenderEdge]
    is_expand: bool = False
    panel_x: float = 0.0
    panel_y: float = 0.0
    panel_w: int = 400
    panel_h: int = 240


class OrthogonalSvgRenderer:
    """纯标准库正交矢量 SVG 渲染器（兼容 Inkscape / Chrome / PDF）。"""

    def __init__(self, raw: dict[str, Any], annotations: dict[str, Any], output: Path) -> None:
        self.raw = raw
        self.ann = annotations
        self.indices, self.owners, self.membership = validate(raw, annotations)
        self.top = raw["top_module"]
        self.mapping: dict[str, Any] = {
            "schema_version": "2.0",
            "raw_digest": raw["raw_digest"],
            "svg_file": output.name,
            "scopes": [],
            "nodes": [],
            "edges": [],
            "hidden_globals": [],
        }
        self.used_ids: set[str] = set()
        self.used_categories: set[str] = set()
        self.used_styles: set[str] = set()
        self.panels_map: dict[str, list[str]] = defaultdict(list)

        for inst in raw["modules"][self.top]["instances"]:
            name, module = inst["instance_name"], inst["module_type"]
            if (
                name in annotations.get("expand_modules", [])
                and module in self.indices
                and module != self.top
            ):
                self.panels_map[module].append(name)

        for name in annotations.get("expand_modules", []):
            if not any(name in names for names in self.panels_map.values()):
                raise ValueError(f"无法展开实例 {name}，请确认其具备独立作用域")

    def uid(self, base: str) -> str:
        stem = re.sub(r"[^A-Za-z0-9_]", "_", base)
        result = stem
        n = 1
        while result in self.used_ids:
            n += 1
            result = f"{stem}_{n}"
        self.used_ids.add(result)
        return result

    def resolve_instance_info(self, module_type: str, inst_name: str) -> tuple[str, str]:
        info = dict(self.ann.get("module_defaults", {}).get(module_type, {}))
        info.update(self.ann.get("instance_overrides", {}).get(inst_name, {}))
        cat = str(info.get("category") or "default")
        if cat not in PALETTE or cat == "zoom":
            cat = "default"
        sub = clean_en(info.get("role") or info.get("summary")) or clean_en(module_type, "Module")
        if len(sub) > 22:
            sub = clean_en(module_type, module_type)
        return cat, sub

    def collect_scope_edges(self, scope: str) -> list[RenderEdge]:
        render_edges: list[RenderEdge] = []
        for eid, edge in self.indices[scope].items():
            field_name, group = self.owners.get((scope, eid), ("", {}))
            ids = group.get("edge_ids", [eid])
            if eid != ids[0]:
                continue
            members = [self.indices[scope][i] for i in ids]
            if field_name == "global_signals":
                loads = {(e["to"]["instance"], e["to"]["port"]) for e in members}
                self.mapping["hidden_globals"].append(
                    {
                        "scope": scope,
                        "net": group["net"],
                        "kind": group["kind"],
                        "raw_edge_ids": ids,
                        "fanout": len(loads),
                    }
                )
                continue

            is_bidir = edge["direction"] == "bidirectional" or edge["kind"] == "inout"
            if field_name == "bus_groups":
                proto = clean_en(group.get("protocol"), "")
                lbl = clean_en(group.get("label"), "")
                display_lbl = lbl or proto or "Bus"
                data_widths = [
                    m.get("width_bits")
                    for m in members
                    if not is_valid_net(m["net"]) and m.get("width_bits")
                ]
                ctrl_cnt = sum(1 for m in members if is_valid_net(m["net"]))
                if data_widths and ctrl_cnt and len(members) == 2:
                    w_lbl = f"{data_widths[0]}b+1b"
                else:
                    widths = [m.get("width_bits") for m in members]
                    w_lbl = f"{sum(widths)}b" if all(w is not None for w in widths) else "?b"
                style_kind = "bus"
                # 复合赋值的多个依赖可能汇入同一引脚，按目标端口去重后统计接口位数。
                if edge["to"]["kind"] == "boundary":
                    widths = {
                        m["to"]["port"]: next(
                            p["width_bits"]
                            for p in self.raw["modules"][scope]["ports"]
                            if p["name"] == m["to"]["port"]
                        )
                        for m in members
                    }
                    w_lbl = f"{sum(widths.values())}b" if all(widths.values()) else "?b"
            else:
                display_lbl = clean_en(edge["net"], edge["net"])
                wb = edge.get("width_bits")
                w_lbl = f"{wb}b" if wb and wb > 1 else ""
                if is_bidir:
                    style_kind = "bidir"
                elif (
                    is_ready_net(edge["net"])
                    or is_ready_net(edge["from"]["port"])
                    or is_ready_net(edge["to"]["port"])
                ):
                    style_kind = "ready"
                elif group.get("style") == "control" or is_control_net(edge["net"]):
                    style_kind = "ctrl"
                else:
                    style_kind = "data"

            label_info = self.ann.get("edge_labels", {}).get(eid, {})
            display_lbl = clean_en(label_info.get("label"), display_lbl)
            if is_bidir:
                style_kind = "bidir"
            elif group.get("style", label_info.get("style")) in ("control", "return"):
                style_kind = "ctrl" if group.get("style", label_info.get("style")) == "control" else "ready"
            self.used_styles.add(style_kind)
            render_edges.append(
                RenderEdge(
                    eid=eid,
                    raw_edge_ids=ids,
                    scope=scope,
                    kind="bus_group" if field_name == "bus_groups" else "direct",
                    style_kind=style_kind,
                    label=display_lbl,
                    width_label=w_lbl,
                    from_ep=edge["from"],
                    to_ep=edge["to"],
                    bidirectional=is_bidir,
                )
            )
        return render_edges

    def fabric_layout(self, boxes, edges, degree):
        """识别集中互联，按双向通道数量及主从关系排列两侧实例。"""
        if len(boxes) < 6:
            return None
        peers = defaultdict(set)
        traffic = defaultdict(int)
        for edge in edges:
            u, v = edge.from_ep["instance"], edge.to_ep["instance"]
            if u in boxes and v in boxes and u != v:
                peers[u].add(v)
                peers[v].add(u)
                traffic[u, v] += len(edge.raw_edge_ids)
        hub = max(boxes, key=lambda n: (len(peers[n]), degree[n]))
        if len(peers[hub]) < 0.8 * (len(boxes) - 1):
            return None
        columns = [[], []]
        for name in boxes:
            if name != hub:
                side = int(boxes[name].highlighted or traffic[name, hub] > traffic[hub, name])
                columns[side].append(name)
        if not all(columns):
            return None
        # 将同侧直接通信的单元尽量相邻放置，减少绕行中间模块的长线。
        for col in columns:
            for i in range(len(col) - 1):
                source = col[i]
                j = max(
                    range(i + 1, len(col)), key=lambda j: traffic[source, col[j]] + traffic[col[j], source]
                )
                col[i + 1], col[j] = col[j], col[i + 1]
        cross = max(
            (traffic[u, v] + traffic[v, u] for col in columns for u, v in zip(col, col[1:])), default=0
        )
        width = max(16, 3 * cross + 2, max(len(b.instance) for b in boxes.values()) + 3)
        gap = 19 if cross > 2 else 8

        def height(n):
            return max(
                9,
                3 * max(traffic[n, hub] + traffic[hub, n], degree[n] - traffic[n, hub] - traffic[hub, n])
                + 3,
            )

        heights = [sum(height(n) + gap for n in col) - gap for col in columns]
        h = max(heights) + 18
        w = 2 * width + 84
        rects = {hub: [width + 36, 9, 12, h - 18]}
        for side, col in enumerate(columns):
            y = (h - heights[side]) // 2
            for name in col:
                rects[name] = [w - width - 16 if side else 16, y, width, height(name)]
                y += height(name) + gap
        return {"size": [w, h], "boxes": rects}

    def layout_panel(self, scope, is_expand):
        """按拓扑自动排布，允许标注用整数网格指定模块所在区域。"""
        edges = self.collect_scope_edges(scope)
        boxes = {}
        degree = defaultdict(int)
        for e in edges:
            for ep in (e.from_ep, e.to_ep):
                degree[ep["instance"]] += 1
        for inst in self.raw["modules"][scope]["instances"]:
            name, mtype = inst["instance_name"], inst["module_type"]
            cat, sub = self.resolve_instance_info(mtype, name)
            zoom = not is_expand and name in self.panels_map.get(mtype, [])
            self.used_categories.add("zoom" if zoom else cat)
            boxes[name] = Box(name, mtype, cat, sub, zoom)
        layout = self.ann.get("layouts", {}).get(scope)
        if not layout:
            layout = self.fabric_layout(boxes, edges, degree)
        if layout:
            w, h = layout["size"]
            if set(layout["boxes"]) != set(boxes):
                raise ValueError(f"{scope} 的布局必须恰好覆盖每个实例")
            for name, box in boxes.items():
                box.x, box.y, box.w, box.h = layout["boxes"][name]
        else:
            # 仅沿正向通路分层。遇到反馈环，将未决节点平铺，避免无限增秩。
            ranks = dict.fromkeys(boxes, 0)
            forward = defaultdict(list)
            incoming = dict.fromkeys(boxes, 0)
            for e in edges:
                u, v = e.from_ep["instance"], e.to_ep["instance"]
                if u in boxes and v in boxes and e.style_kind in ("bus", "data") and u != v:
                    if v not in forward[u]:
                        incoming[v] += 1
                        forward[u].append(v)
            queue = [n for n in boxes if not incoming[n]]
            for u in queue:
                for v in forward[u]:
                    ranks[v] = max(ranks[v], ranks[u] + 1)
                    incoming[v] -= 1
                    if not incoming[v]:
                        queue.append(v)
            for i, name in enumerate(n for n in boxes if incoming[n]):
                ranks[name] = i % math.ceil(math.sqrt(len(boxes)))
            columns = defaultdict(list)
            for name in sorted(boxes, key=lambda n: self.membership.get((scope, n), len(boxes))):
                columns[ranks[name]].append(name)
            bw = max(
                [15] + [math.ceil(max(len(b.instance), len(b.subtitle)) * 1.05) + 2 for b in boxes.values()]
            )
            bh = max([10] + [2 * degree[n] + 2 for n in boxes])
            rows = max(map(len, columns.values()), default=1)
            w = 32 + bw * max(1, len(columns)) + 14 * max(0, len(columns) - 1)
            h = max(18 + (bh + 10) * rows - 10, degree[scope] * 3 + 8)
            for col, rank in enumerate(sorted(columns)):
                for row, name in enumerate(columns[rank]):
                    b = boxes[name]
                    b.w, b.h = bw, bh
                    b.x = 16 + col * (bw + 14)
                    b.y = (h - len(columns[rank]) * (bh + 10) + 10) // 2 + row * (bh + 10)
        occupied = []
        for box in boxes.values():
            rect = (box.x, box.y, box.right, box.bottom)
            if (
                not all(type(n) is int for n in (*rect, w, h))
                or box.w < 5
                or box.h < 5
                or min(box.x, box.y, w - box.right, h - box.bottom) < 2
            ):
                raise ValueError(f"{scope} 内 {box.instance} 的布局尺寸无效")
            if any(intersects(rect, other) for other in occupied):
                raise ValueError(f"{scope} 内 {box.instance} 与其他框重叠")
            occupied.append(rect)
        return PanelLayout(
            scope,
            PANEL_FILL_EXPAND if is_expand else PANEL_FILL_MAIN,
            boxes,
            edges,
            is_expand=is_expand,
            panel_w=w * 10,
            panel_h=h * 10,
        )

    def draw_defs(self) -> str:
        """定义跨渲染器 100% 兼容的线性微渐变与锐利燕尾箭头标记（零滤镜）。"""

        def vgrad(gid: str, c_top: str, c_bot: str) -> str:
            return (
                f'<linearGradient id="{gid}" x1="0%" y1="0%" x2="0%" y2="100%">'
                f'<stop offset="0%" stop-color="{c_top}"/>'
                f'<stop offset="100%" stop-color="{c_bot}"/></linearGradient>'
            )

        def marker(
            mid: str,
            color: str,
            w: float = 8.0,
            h: float = 5.8,
            start: bool = False,
            pin_offset: float = 0.0,
        ) -> str:
            cy = h / 2.0
            notch = 1.9
            if start:
                ref_x = 0.7 - pin_offset
                pts = f"{w - 0.3:.1f},0.3 0.2,{cy:.1f} {w - 0.3:.1f},{h - 0.3:.1f} {w - notch:.1f},{cy:.1f}"
            else:
                ref_x = w - 0.7 + pin_offset
                pts = f"0.3,0.3 {w - 0.2:.1f},{cy:.1f} 0.3,{h - 0.3:.1f} {notch:.1f},{cy:.1f}"
            return (
                f'<marker id="{mid}" viewBox="0 0 {w:.1f} {h:.1f}" refX="{ref_x:.1f}" refY="{cy:.1f}" '
                f'markerUnits="userSpaceOnUse" markerWidth="{w:.1f}" markerHeight="{h:.1f}" orient="auto">'
                f'<polygon points="{pts}" fill="{color}"/></marker>'
            )

        grads = [
            vgrad("grad_panel_main", "#F7F9FC", "#EEF2F7"),
            vgrad("grad_panel_expand", "#FFFDF6", "#FCF3DB"),
            (
                '<linearGradient id="grad_zoom_frustum" x1="0%" y1="50%" x2="100%" y2="50%">'
                '<stop offset="0%" stop-color="#F59E0B" stop-opacity="0.10"/>'
                '<stop offset="100%" stop-color="#D97706" stop-opacity="0.025"/></linearGradient>'
            ),
        ]
        for cat, (c_top, c_bot, _) in CARD_THEMES.items():
            grads.append(vgrad(f"grad_card_{cat}", c_top, c_bot))

        markers = [
            marker("arr_bus", DATA_COLOR, w=9.0, h=6.6),
            marker("arr_data", DATA_COLOR, w=7.8, h=5.6),
            marker("arr_ready", READY_COLOR, w=7.8, h=5.6),
            marker("arr_ctrl", CTRL_COLOR, w=7.8, h=5.6),
            marker("arr_bidir_end", BIDIR_COLOR, w=8.0, h=5.8),
            marker("arr_bidir_start", BIDIR_COLOR, w=8.0, h=5.8, start=True),
            marker("arr_bus_pin", DATA_COLOR, w=9.0, h=6.6, pin_offset=3.4),
            marker("arr_data_pin", DATA_COLOR, w=7.8, h=5.6, pin_offset=3.4),
            marker("arr_ready_pin", READY_COLOR, w=7.8, h=5.6, pin_offset=3.4),
            marker("arr_ctrl_pin", CTRL_COLOR, w=7.8, h=5.6, pin_offset=3.4),
            marker("arr_bidir_end_pin", BIDIR_COLOR, w=8.0, h=5.8, pin_offset=3.4),
            marker("arr_bidir_start_pin", BIDIR_COLOR, w=8.0, h=5.8, start=True, pin_offset=3.4),
        ]
        return "<defs>" + "".join(grads) + "".join(markers) + "</defs>"

    def render_panel(self, panel):
        """先布线再放置标签。映射只登记真正画出的边与端点。"""
        scope, boxes = panel.scope, panel.boxes
        w, h = panel.panel_w // 10, panel.panel_h // 10
        router = Router(w, h)
        self.mapping["scopes"].append(scope)
        p_grad = "grad_panel_expand" if panel.is_expand else "grad_panel_main"
        p_stroke = PANEL_STROKE_EXPAND if panel.is_expand else PANEL_STROKE_MAIN
        p_inner = "#E6CC94" if panel.is_expand else "#CBD5E1"
        out = [
            f'<g id="{self.uid("panel_" + scope)}" transform="translate({panel.panel_x},{panel.panel_y})">',
            f'<rect x="2.5" y="3.5" width="{w * 10}" height="{h * 10}" rx="8" fill="#0F172A" fill-opacity="0.05"/>',
            f'<rect width="{w * 10}" height="{h * 10}" rx="8" fill="url(#{p_grad})" stroke="{p_stroke}" stroke-width="1.85"/>',
            f'<rect x="2.5" y="2.5" width="{w * 10 - 5}" height="{h * 10 - 5}" rx="6" fill="none" stroke="{p_inner}" stroke-width="0.85" stroke-opacity="0.8"/>',
        ]

        def text(
            x,
            y,
            label,
            size=13,
            color=DATA_COLOR,
            font=FONT_SANS,
            weight=400,
            anchor="middle",
        ):
            return (
                f'<text x="{10 * x:.1f}" y="{10 * y:.1f}" text-anchor="{anchor}" font-family=\'{font}\' '
                f'font-size="{size}" font-weight="{weight}" fill="{color}">{esc(clean_en(label, "?"))}</text>'
            )

        for b in boxes.values():
            router.obstacle((b.x, b.y, b.right, b.bottom))
        for group in self.ann.get("groups", []):
            if group["scope"] != scope:
                continue
            members = [boxes[name] for name in group["members"]]
            x0, y0, x1, y1 = bounds([(b.x, b.y) for b in members] + [(b.right, b.bottom) for b in members])
            label = clean_en(group.get("label"), "Group")
            x, y = x0 - 1, y0 - 3.6
            router.frame(x0 - 1, y0 - 4, x1 + 1, y1 + 1)
            g_stroke = "#C2AA80" if panel.is_expand else "#8E9BAE"
            g_op = "0.62" if panel.is_expand else "0.68"
            out.append(
                f'<rect x="{10 * x}" y="{10 * y}" width="{10 * (x1 + 1 - x)}" height="{10 * (y1 + 1 - y)}" '
                f'rx="6" stroke="{g_stroke}" fill="#FFFFFF" fill-opacity="{g_op}" stroke-width="1.15" stroke-dasharray="4.5,3"/>'
            )
            obs_right = min(x1 + 0.5, max(x0 + 4.8, x0 + len(label) * 0.87 + 0.8))
            router.obstacle((x0 - 0.4, y0 - 3, obs_right, y0 - 0.7))
            # 左上角精致胶囊标签徽章（严格落在已登记的标题障碍框内部）
            bx_pill = 10 * x0 - 2.0
            by_pill = 10 * y0 - 28.2
            bh_pill = 17.6
            max_pill_w = max(28.0, 10 * obs_right - bx_pill)
            char_units = sum(0.37 if ch in "iIl., " else 0.82 if ch in "MW" else 0.65 for ch in label)
            pill_font_sz = min(10.8, max(8.6, (max_pill_w - 21.5) / max(1.0, char_units)))
            bw_pill = min(max_pill_w, max(44.0, 21.5 + char_units * pill_font_sz))
            p_fill = "#FAF0D7" if panel.is_expand else "#E9EFF6"
            p_bdr = "#CCA86B" if panel.is_expand else "#94A3B8"
            p_dot = "#9A671E" if panel.is_expand else "#475569"
            p_txt = "#3D280C" if panel.is_expand else "#1E293B"
            out.append(
                f'<rect x="{bx_pill:.1f}" y="{by_pill:.1f}" width="{bw_pill:.1f}" height="{bh_pill:.1f}" '
                f'rx="4.5" fill="{p_fill}" stroke="{p_bdr}" stroke-width="0.9"/>'
                f'<circle cx="{bx_pill + 7.8:.1f}" cy="{by_pill + bh_pill / 2:.1f}" r="2.0" fill="{p_dot}"/>'
                f'<text x="{bx_pill + 13.6:.1f}" y="{by_pill + 12.2:.1f}" text-anchor="start" '
                f"font-family='{FONT_SANS}' font-size=\"{pill_font_sz:.1f}\" font-weight=\"700\" fill=\"{p_txt}\">"
                f"{esc(label)}</text>"
            )

        # 统一渲染模块卡片底层柔和投影（不占用 node__ 前缀，确保几何检测零偏移）
        shadows = [f'<g id="{self.uid("shadows_" + scope)}">']
        for b in boxes.values():
            sh_color = "#92400E" if b.highlighted else "#0F172A"
            sh_op = "0.13" if b.highlighted else "0.065"
            shadows.append(
                f'<rect x="{b.x * 10 + 2.2:.1f}" y="{b.y * 10 + 2.8:.1f}" width="{b.w * 10}" height="{b.h * 10}" '
                f'rx="5.5" fill="{sh_color}" fill-opacity="{sh_op}"/>'
            )
        shadows.append("</g>")
        out.append("".join(shadows))

        # 每个边界接点单独登记，保证同一端口通往不同负载的分支可逐条追溯。
        pins = defaultdict(list)
        for edge in panel.edges:
            for index, ep in enumerate((edge.from_ep, edge.to_ep)):
                if ep["kind"] != "boundary":
                    continue
                other = (edge.to_ep, edge.from_ep)[index]
                b = boxes.get(other["instance"])
                right = b.cx > w / 2 if b and b.cx != w / 2 else bool(index)
                pins[(w if right else 0, other["instance"])].append((edge, index))
        endpoints = {}
        slots = defaultdict(set)
        pin_groups = defaultdict(list)
        for (x, name), entries in pins.items():
            mid = boxes[name].cy if name in boxes else h / 2
            entries.sort(key=lambda item: item[0].to_ep["kind"] == "boundary")
            for i, (edge, index) in enumerate(entries):
                wanted = mid + (i - (len(entries) - 1) / 2) * 3
                choices = (y for y in range(3, h - 1) if y not in slots[x])
                y = min(choices, key=lambda y: abs(y - wanted), default=None)
                if y is None:
                    raise ValueError(f"{scope} 边界引脚过密，请增大面板高度")
                slots[x].update(range(y - 2, y + 3))
                endpoints[edge.eid, index] = (x, y)
                color = COLORS[edge.style_kind]
                label = (
                    edge.label
                    if edge.kind == "bus_group" or edge.eid in self.ann.get("edge_labels", {})
                    else (edge.from_ep, edge.to_ep)[index]["port"]
                )
                if edge.width_label and (
                    edge.kind == "bus_group" or edge.eid in self.ann.get("edge_labels", {})
                ):
                    label += " " + edge.width_label
                span = min(
                    13,
                    len(label) * 0.72 + 1.3,
                    abs(x - boxes[name].cx) - boxes[name].w / 2 - 1 if name in boxes else 13,
                )
                if span <= 1:
                    raise ValueError(f"{name} 与芯片边界间距不足，无法布置引脚")
                size = round(min(12.2, 10 * (span - 1.05) / max(0.75, len(label) * 0.62)), 1)
                router.obstacle((w - span if x else 0, y - 1.95, w if x else span, y - 0.4))
                key = "inout" if edge.bidirectional else ("output" if index else "input")
                px, py = x * 10, y * 10
                # 使用 polygon + circle 绘制芯片级 I/O 焊盘，避免被回归几何检测误判为模块矩形
                tx_px = px - 8.2 if x else px + 8.2
                ty_px = py - 5.6
                tw_est = len(label) * size * 0.58 + 5.0
                hx0 = tx_px - tw_est if x else tx_px - 2.0
                hx1 = tx_px + 2.0 if x else tx_px + tw_est
                hy0, hy1 = ty_px - size + 1.2, ty_px + 2.6
                pin_groups[key].append(
                    f'<polygon points="{hx0:.1f},{hy0:.1f} {hx1:.1f},{hy0:.1f} {hx1:.1f},{hy1:.1f} {hx0:.1f},{hy1:.1f}" '
                    f'fill="{panel.fill}" fill-opacity="0.93"/>'
                    f'<polygon points="{px - 3.5:.1f},{py - 3.5:.1f} {px + 3.5:.1f},{py - 3.5:.1f} '
                    f'{px + 3.5:.1f},{py + 3.5:.1f} {px - 3.5:.1f},{py + 3.5:.1f}" '
                    f'fill="#FFFFFF" stroke="{color}" stroke-width="1.5"/>'
                    f'<circle cx="{px}" cy="{py}" r="1.7" fill="{color}"/>'
                    + text(
                        x + (-0.84 if x else 0.84),
                        y - 0.56,
                        label,
                        size,
                        color,
                        weight=600 if edge.kind == "bus_group" else 500,
                        anchor="end" if x else "start",
                    )
                )
        # 延迟到连线绘制之后再输出边界引脚焊盘，使焊盘稳压输入线头且与输出箭头边缘无缝衔接

        def order(e):
            a, b = boxes.get(e.from_ep["instance"]), boxes.get(e.to_ep["instance"])
            if a is None or b is None:
                return 0, 0
            gap = max(0, a.x - b.right, b.x - a.right) + max(0, a.y - b.bottom, b.y - a.bottom)
            aligned = a.x < b.right and b.x < a.right or a.y < b.bottom and b.y < a.bottom
            return (1 if aligned else 2), gap, int(e.style_kind in ("ctrl", "ready"))

        # 共享投影区间的实例对按顺序分配平行通道，返回束优先放在下方。
        pairs = defaultdict(list)
        for edge in sorted(panel.edges, key=order):
            if edge.from_ep["kind"] == edge.to_ep["kind"] == "instance":
                pairs[tuple(sorted((edge.from_ep["instance"], edge.to_ep["instance"])))].append(edge)
        preferred = {}
        for (u, v), bundle in pairs.items():
            a, b = boxes[u], boxes[v]
            for axis, lo, hi in [
                (1, max(a.y, b.y), min(a.bottom, b.bottom)),
                (0, max(a.x, b.x), min(a.right, b.right)),
            ]:
                if hi - lo < 3 * len(bundle) - 1:
                    continue
                for i, e in enumerate(bundle):
                    preferred[e.eid] = (axis, round((hi + lo + 3 * (2 * i - len(bundle) + 1)) / 2))
                break
        paths = {}
        for e in sorted(panel.edges, key=order):
            a, b = (
                endpoints.get((e.eid, i), boxes.get(ep["instance"]))
                for i, ep in enumerate([e.from_ep, e.to_ep])
            )
            try:
                paths[e.eid] = router.route(a, b, preferred.get(e.eid))
            except ValueError as err:
                raise ValueError(f"{e.eid}（{e.label}）{err}") from err

        for e in sorted(
            panel.edges,
            key=lambda e: sum(
                abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(paths[e.eid], paths[e.eid][1:])
            ),
        ):
            points = paths[e.eid]
            d = rounded_ortho_path(points, scale=10, radius=4)
            color = COLORS[e.style_kind]
            dash = ' stroke-dasharray="5.2,3.4"' if e.style_kind == "ctrl" else ""
            to_pin_sfx = "_pin" if e.to_ep["kind"] == "boundary" else ""
            from_pin_sfx = "_pin" if e.from_ep["kind"] == "boundary" else ""
            marker = ("bidir_end" if e.bidirectional else e.style_kind) + to_pin_sfx
            start = (
                f' marker-start="url(#arr_bidir_start{from_pin_sfx})"' if e.bidirectional else ""
            )
            sw = 2.15 if e.style_kind == "bus" else (1.6 if e.bidirectional else 1.5)
            uid = self.uid(f"edge__{scope}__{e.eid.split('::')[-1]}")
            out.append(
                f'<g id="{uid}"><path d="{d}" stroke="{panel.fill}" fill="none" stroke-width="5.4" class="crossing-gap"/>'
                f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"{dash}{start} marker-end="url(#arr_{marker})"/>'
            )
            if e.from_ep["kind"] == e.to_ep["kind"] == "instance":
                clean_lbl = clean_en(e.label, "?")
                clean_w = clean_en(e.width_label, "") if e.width_label else ""
                full_label = clean_lbl + ("  " + clean_w if clean_w else "")
                place = None
                size = 12.0
                width_grid = 1.0
                for size in (12.2, 11.5, 10.8, 10.0):
                    width_grid = (
                        0.52
                        + sum(
                            0.34 if ch in "iIl .tfr1" else 0.86 if ch in "WM" else 0.61
                            for ch in full_label
                        )
                        * size
                        / 10
                    )
                    place = router.label(points, width_grid, bool(clean_w))
                    if place:
                        break
                rotated = False
                if not place:
                    # 密集的竖向并行线允许沿线竖排，文字仍为可编辑的 SVG 文本。
                    for size in (12.0, 11.2, 10.5, 9.8):
                        width_grid = len(full_label) * 0.064 * size + 0.55
                        place = router.vertical_label(points, width_grid)
                        if place:
                            rotated = True
                            break
                if place:
                    cx, cy, x, y, horizontal = place
                    if clean_w:
                        if horizontal:
                            out.append(
                                f'<line x1="{10 * x - 2.7:.1f}" y1="{10 * y + 3.8:.1f}" '
                                f'x2="{10 * x + 2.7:.1f}" y2="{10 * y - 3.8:.1f}" '
                                f'stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>'
                            )
                        else:
                            out.append(
                                f'<line x1="{10 * x - 3.6:.1f}" y1="{10 * y + 2.6:.1f}" '
                                f'x2="{10 * x + 3.6:.1f}" y2="{10 * y - 2.6:.1f}" '
                                f'stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>'
                            )
                    if clean_w:
                        w_sz = round(size * 0.92, 1)
                        tspan_body = (
                            f'<tspan font-weight="600">{esc(clean_lbl)} </tspan>'
                            f'<tspan font-family=\'{FONT_MONO}\' font-size="{w_sz}" font-weight="500" '
                            f'fill-opacity="0.88" dx="1.8">{esc(clean_w)}</tspan>'
                        )
                    else:
                        tspan_body = f'<tspan font-weight="500">{esc(clean_lbl)}</tspan>'
                    pad_w = width_grid * 10 + 1.8
                    pad_h = size + 3.2
                    if rotated:
                        ty_off = 3.8 if cx < x else 4.2
                        out.append(
                            f'<g transform="translate({cx * 10:.1f},{cy * 10:.1f}) rotate(-90)">'
                            f'<rect x="{-pad_w / 2:.1f}" y="{ty_off - size + 1.2:.1f}" width="{pad_w:.1f}" height="{pad_h:.1f}" '
                            f'rx="2.5" fill="{panel.fill}" fill-opacity="0.92"/>'
                            f'<text xml:space="preserve" x="0" y="{ty_off:.1f}" text-anchor="middle" font-family=\'{FONT_SANS}\' '
                            f'font-size="{size}" fill="{color}">{tspan_body}</text></g>'
                        )
                    else:
                        if horizontal:
                            base_y = 10 * cy + (3.3 if cy < y else 4.6)
                        else:
                            base_y = 10 * cy + 4.0
                        out.append(
                            f'<rect x="{10 * cx - pad_w / 2:.1f}" y="{base_y - size + 1.2:.1f}" '
                            f'width="{pad_w:.1f}" height="{pad_h:.1f}" rx="2.5" fill="{panel.fill}" fill-opacity="0.92"/>'
                            f'<text xml:space="preserve" x="{10 * cx:.1f}" y="{base_y:.1f}" text-anchor="middle" font-family=\'{FONT_SANS}\' '
                            f'font-size="{size}" fill="{color}">{tspan_body}</text>'
                        )
                else:
                    print(f"警告：{e.eid} 标签空间不足，完整名称保留于旁表。", file=sys.stderr)
            out.append("</g>")
            self.mapping["edges"].append(
                dict(
                    svg_id=uid,
                    scope=scope,
                    kind=e.kind,
                    from_instance=e.from_ep["instance"],
                    to_instance=e.to_ep["instance"],
                    raw_edge_ids=e.raw_edge_ids,
                    label=f"{e.label} [{e.width_label}]" if e.width_label else e.label,
                )
            )
        for key, shapes in pin_groups.items():
            uid = self.uid(f"node__{scope}__{scope}__{key}")
            out.append(f'<g id="{uid}">' + "".join(shapes) + "</g>")
            self.mapping["nodes"].append(
                dict(svg_id=uid, scope=scope, instance=scope, module=scope, kind="boundary")
            )
        for b in boxes.values():
            uid = self.uid(f"node__{scope}__{b.instance}")
            cat_key = "zoom" if b.highlighted else b.category
            _, border, _ = PALETTE[cat_key]
            _, _, accent = CARD_THEMES[cat_key]
            bx, by, bw, bh = b.x * 10, b.y * 10, b.w * 10, b.h * 10
            sw_box = 2.05 if b.highlighted else 1.55
            # 第一个子 rect 必须严格保持 (bx, by, bw, bh)，与几何避障校验契约完全一致
            out.append(
                f'<g id="{uid}"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5.5" '
                f'fill="url(#grad_card_{cat_key})" stroke="{border}" stroke-width="{sw_box}"/>'
            )
            is_spine = b.category == "interconnect" and b.h >= b.w * 2.0 and not b.highlighted
            if is_spine:
                out.append(
                    f'<rect x="{bx + 2.2:.1f}" y="{by + 2.2:.1f}" width="{bw - 4.4:.1f}" height="{bh - 4.4:.1f}" '
                    'rx="4.0" fill="none" stroke="#FFFFFF" stroke-opacity="0.72" stroke-width="0.9"/>'
                )
                rail_y0, rail_y1 = by + 12, by + bh - 12
                out.append(
                    f'<line x1="{bx + 7.5:.1f}" y1="{rail_y0}" x2="{bx + 7.5:.1f}" y2="{rail_y1}" '
                    'stroke="#94A3B8" stroke-width="1.0" stroke-dasharray="3.5,3" stroke-opacity="0.72"/>'
                    f'<line x1="{bx + bw - 7.5:.1f}" y1="{rail_y0}" x2="{bx + bw - 7.5:.1f}" y2="{rail_y1}" '
                    'stroke="#94A3B8" stroke-width="1.0" stroke-dasharray="3.5,3" stroke-opacity="0.72"/>'
                )
                cy_px = 10 * b.cy
                for tick_y in range(by + 26, by + bh - 20, 26):
                    if abs(tick_y - cy_px) < 38:
                        continue
                    out.append(
                        f'<line x1="{bx + 14:.1f}" y1="{tick_y}" x2="{bx + bw - 14:.1f}" y2="{tick_y}" '
                        'stroke="#CBD5E1" stroke-width="1.0" stroke-opacity="0.75"/>'
                    )
                plate_w = max(36.0, bw - 16.0)
                plate_x = 10 * b.cx - plate_w / 2
                out.append(
                    f'<rect x="{plate_x:.1f}" y="{cy_px - 26:.1f}" width="{plate_w:.1f}" height="52" '
                    'rx="4.5" fill="#FFFFFF" fill-opacity="0.9" stroke="#94A3B8" stroke-width="1.0"/>'
                    f'<line x1="{plate_x + 7:.1f}" y1="{cy_px - 21.5:.1f}" x2="{plate_x + plate_w - 7:.1f}" '
                    f'y2="{cy_px - 21.5:.1f}" stroke="{accent}" stroke-width="2.1" stroke-linecap="round"/>'
                )
                title_sz = min(18.0, (plate_w - 10) / max(1, len(b.subtitle) * 0.62))
                inst_sz = min(11.5, (plate_w - 8) / max(1, len(b.instance) * 0.65))
                out.append(text(b.cx, b.cy - 0.15, b.subtitle, round(title_sz, 1), "#0F172A", FONT_SERIF, 700))
                out.append(text(b.cx, b.cy + 1.65, b.instance, round(inst_sz, 1), "#475569", FONT_MONO, 500))
            else:
                if b.highlighted:
                    out.append(
                        f'<rect x="{bx + 3.2:.1f}" y="{by + 3.2:.1f}" width="{bw - 6.4:.1f}" height="{bh - 6.4:.1f}" '
                        'rx="3.5" fill="none" stroke="#D48117" stroke-opacity="0.58" stroke-width="1.0" stroke-dasharray="3.5,2.5"/>'
                    )
                else:
                    out.append(
                        f'<rect x="{bx + 1.8:.1f}" y="{by + 1.8:.1f}" width="{bw - 3.6:.1f}" height="{bh - 3.6:.1f}" '
                        'rx="4.0" fill="none" stroke="#FFFFFF" stroke-opacity="0.68" stroke-width="0.9"/>'
                    )
                # 顶部贴合圆角的精致功能强调色条
                rt = 4.8
                d_bar = (
                    f"M {bx + 0.8:.1f},{by + 4.3:.1f} L {bx + 0.8:.1f},{by + rt:.1f} "
                    f"Q {bx + 0.8:.1f},{by + 0.8:.1f} {bx + rt:.1f},{by + 0.8:.1f} "
                    f"L {bx + bw - rt:.1f},{by + 0.8:.1f} "
                    f"Q {bx + bw - 0.8:.1f},{by + 0.8:.1f} {bx + bw - 0.8:.1f},{by + rt:.1f} "
                    f"L {bx + bw - 0.8:.1f},{by + 4.3:.1f} Z"
                )
                out.append(f'<path d="{d_bar}" fill="{accent}" fill-opacity="0.86"/>')
                max_title = 18.0 if b.highlighted else 16.0
                size = min(max_title, (bw - 22) / max(1, len(b.subtitle) * 0.59))
                inst_sz = min(11.5, (bw - 18) / max(1, len(b.instance) * 0.65))
                inst_color = "#78450A" if b.highlighted else "#475569"
                out.append(text(b.cx, b.cy - 0.22, b.subtitle, round(size, 1), "#0F172A", FONT_SERIF, 700))
                out.append(
                    text(b.cx, b.cy + 1.68, b.instance, round(inst_sz, 1), inst_color, FONT_MONO, 500)
                )
            out.append("</g>")
            self.mapping["nodes"].append(
                dict(svg_id=uid, scope=scope, instance=b.instance, module=b.module, kind="instance")
            )
        out.append("</g>")
        return out

    def render_legend(self, total_w: float, y_top: float) -> tuple[str, float]:
        """居中绘制顶会论文级分区紧凑全英文底栏图例。"""
        block_items: list[tuple[str, float]] = []
        for cat in ("compute", "storage", "control", "io", "interconnect", "zoom", "default"):
            if cat not in self.used_categories:
                continue
            _, border, label = PALETTE[cat]
            _, _, accent = CARD_THEMES[cat]
            svg = (
                f'<rect x="0" y="-8.8" width="14" height="11" rx="2.5" fill="url(#grad_card_{cat})" stroke="{border}" stroke-width="1.2"/>'
                f'<rect x="0.7" y="-8.1" width="12.6" height="2.2" rx="1" fill="{accent}" fill-opacity="0.88"/>'
                f'<text x="19" y="0.5" font-family=\'{FONT_SANS}\' font-size="10.2" font-weight="500" fill="#1E293B">{esc(label)}</text>'
            )
            block_items.append((svg, 19 + len(label) * 6.2 + 14))

        signal_items: list[tuple[str, float]] = []
        style_defs = [
            (
                "bus",
                "Bus",
                f'<line x1="0" y1="-2.8" x2="23" y2="-2.8" stroke="{DATA_COLOR}" stroke-width="2.15" marker-end="url(#arr_bus)"/>'
                f'<line x1="7.5" y1="0.8" x2="12.2" y2="-6.4" stroke="{DATA_COLOR}" stroke-width="1.4" stroke-linecap="round"/>',
            ),
            (
                "data",
                "Data",
                f'<line x1="0" y1="-2.8" x2="22" y2="-2.8" stroke="{DATA_COLOR}" stroke-width="1.5" marker-end="url(#arr_data)"/>',
            ),
            (
                "ready",
                "Return",
                f'<line x1="0" y1="-2.8" x2="22" y2="-2.8" stroke="{READY_COLOR}" stroke-width="1.5" marker-end="url(#arr_ready)"/>',
            ),
            (
                "ctrl",
                "Control",
                f'<line x1="0" y1="-2.8" x2="22" y2="-2.8" stroke="{CTRL_COLOR}" stroke-width="1.45" stroke-dasharray="4,2.6" marker-end="url(#arr_ctrl)"/>',
            ),
            (
                "bidir",
                "Inout",
                f'<line x1="2" y1="-2.8" x2="22" y2="-2.8" stroke="{BIDIR_COLOR}" stroke-width="1.55" marker-start="url(#arr_bidir_start)" marker-end="url(#arr_bidir_end)"/>',
            ),
        ]
        for st, lbl, glyph in style_defs:
            if st not in self.used_styles:
                continue
            svg = (
                glyph
                + f'<text x="28" y="0.5" font-family=\'{FONT_SANS}\' font-size="10.2" font-weight="500" fill="#1E293B">{esc(lbl)}</text>'
            )
            signal_items.append((svg, 28 + len(lbl) * 6.2 + 14))

        if self.panels_map:
            svg = (
                f'<line x1="2" y1="-2.8" x2="20" y2="-2.8" stroke="{ZOOM_COLOR}" stroke-width="1.5" stroke-dasharray="4,2.8" stroke-linecap="round"/>'
                f'<circle cx="2" cy="-2.8" r="2.0" fill="#FFFDF6" stroke="{ZOOM_COLOR}" stroke-width="1.1"/>'
                f'<circle cx="20" cy="-2.8" r="2.0" fill="#FFFDF6" stroke="{ZOOM_COLOR}" stroke-width="1.1"/>'
                f'<text x="27" y="0.5" font-family=\'{FONT_SANS}\' font-size="10.2" font-weight="500" fill="#1E293B">Zoom-In</text>'
            )
            signal_items.append((svg, 27 + 7 * 5.7 + 14))

        tag_blocks_w = 46.0 if block_items else 0.0
        tag_signals_w = 50.0 if signal_items else 0.0
        blocks_w = sum(w for _, w in block_items) - (14.0 if block_items else 0.0)
        signals_w = sum(w for _, w in signal_items) - (14.0 if signal_items else 0.0)
        sep_w = 22.0 if (block_items and signal_items) else 0.0
        row1_w = tag_blocks_w + blocks_w + sep_w + tag_signals_w + signals_w

        hidden_chips: list[tuple[str, float]] = []
        for g in self.mapping["hidden_globals"]:
            token = f"{clean_en(g['scope'], 'scope')}.{clean_en(g['net'], 'net')} ({g['fanout']})"
            cw = len(token) * 5.65 + 14.0
            hidden_chips.append((token, cw))
        tag_hidden_w = 112.0 if hidden_chips else 0.0
        chips_w = sum(cw for _, cw in hidden_chips) + 8.0 * max(0, len(hidden_chips) - 1)
        row2_w = (tag_hidden_w + chips_w) if hidden_chips else 0.0

        bar_w = max(row1_w, row2_w) + 36.0
        bar_h = 54.0 if hidden_chips else 30.0
        factor = min(1.36, (total_w - 20.0) / bar_w)
        bx = (total_w - bar_w) / 2.0

        out = [
            f'<g id="legend" transform="translate({total_w / 2:.1f},{y_top:.1f}) scale({factor:.4f}) translate({-total_w / 2:.1f},{-y_top:.1f})">',
            f'<rect x="{bx + 1.8:.1f}" y="{y_top + 2.2:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="7" fill="#0F172A" fill-opacity="0.045"/>',
            f'<rect x="{bx:.1f}" y="{y_top:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="7" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.15"/>',
        ]
        if hidden_chips:
            div_y = y_top + 28.5
            out.append(
                f'<path d="M {bx + 0.6:.1f},{div_y:.1f} L {bx + bar_w - 0.6:.1f},{div_y:.1f} '
                f'L {bx + bar_w - 0.6:.1f},{y_top + bar_h - 6.5:.1f} '
                f'Q {bx + bar_w - 0.6:.1f},{y_top + bar_h - 0.6:.1f} {bx + bar_w - 6.5:.1f},{y_top + bar_h - 0.6:.1f} '
                f'L {bx + 6.5:.1f},{y_top + bar_h - 0.6:.1f} '
                f'Q {bx + 0.6:.1f},{y_top + bar_h - 0.6:.1f} {bx + 0.6:.1f},{y_top + bar_h - 6.5:.1f} Z" '
                'fill="#F8FAFC"/>'
                f'<line x1="{bx + 1:.1f}" y1="{div_y:.1f}" x2="{bx + bar_w - 1:.1f}" y2="{div_y:.1f}" stroke="#E2E8F0" stroke-width="1.0"/>'
            )

        cx = bx + (bar_w - row1_w) / 2.0
        cy = y_top + 18.0
        if block_items:
            out.append(
                f'<text x="{cx:.1f}" y="{cy + 0.2:.1f}" font-family=\'{FONT_SANS}\' font-size="8.6" '
                'font-weight="700" letter-spacing="0.5" fill="#64748B">BLOCKS</text>'
            )
            cx += tag_blocks_w
            for idx, (svg, w_item) in enumerate(block_items):
                out.append(f'<g transform="translate({cx:.1f},{cy:.1f})">{svg}</g>')
                cx += w_item - (14.0 if idx == len(block_items) - 1 else 0.0)
        if block_items and signal_items:
            sep_x = cx + sep_w / 2.0
            out.append(
                f'<line x1="{sep_x:.1f}" y1="{cy - 9.5:.1f}" x2="{sep_x:.1f}" y2="{cy + 3.5:.1f}" '
                'stroke="#CBD5E1" stroke-width="1.1"/>'
            )
            cx += sep_w
        if signal_items:
            out.append(
                f'<text x="{cx:.1f}" y="{cy + 0.2:.1f}" font-family=\'{FONT_SANS}\' font-size="8.6" '
                'font-weight="700" letter-spacing="0.5" fill="#64748B">SIGNALS</text>'
            )
            cx += tag_signals_w
            for svg, w_item in signal_items:
                out.append(f'<g transform="translate({cx:.1f},{cy:.1f})">{svg}</g>')
                cx += w_item

        if hidden_chips:
            hx = bx + (bar_w - row2_w) / 2.0
            hy = y_top + 44.5
            out.append(
                f'<text x="{hx:.1f}" y="{hy:.1f}" font-family=\'{FONT_SANS}\' font-size="8.5" '
                'font-weight="700" letter-spacing="0.4" fill="#64748B">HIDDEN GLOBALS</text>'
            )
            hx += tag_hidden_w
            for token, cw in hidden_chips:
                out.append(
                    f'<rect x="{hx:.1f}" y="{hy - 11.2:.1f}" width="{cw:.1f}" height="15.6" rx="3.8" '
                    'fill="#FFFFFF" stroke="#CBD5E1" stroke-width="0.85"/>'
                    f'<text x="{hx + cw / 2:.1f}" y="{hy - 0.3:.1f}" text-anchor="middle" '
                    f"font-family='{FONT_MONO}' font-size=\"9.2\" font-weight=\"500\" fill=\"#334155\">"
                    f"{esc(token)}</text>"
                )
                hx += cw + 8.0

        out.append("</g>")
        return "".join(out), bar_h * factor

    def build_svg(self) -> str:
        main_panel = self.layout_panel(self.top, is_expand=False)
        expand_panels: list[tuple[list[str], PanelLayout]] = []
        for module, inst_names in self.panels_map.items():
            ep = self.layout_panel(module, is_expand=True)
            expand_panels.append((inst_names, ep))

        max_h = max([main_panel.panel_h] + [ep.panel_h for _, ep in expand_panels])
        margin_x = 24.0
        margin_y = 22.0

        main_panel.panel_x = margin_x
        main_panel.panel_y = margin_y + (max_h - main_panel.panel_h) / 2.0

        cur_x = main_panel.panel_x + main_panel.panel_w
        for _, ep in expand_panels:
            # 为右侧展开面板左侧外部引脚与双红虚线视锥留足宽裕净空
            gap_between_labels = 104.0
            ep.panel_x = cur_x + gap_between_labels
            ep.panel_y = margin_y + (max_h - ep.panel_h) / 2.0
            cur_x = ep.panel_x + ep.panel_w

        content_w = cur_x + margin_x
        legend_y = margin_y + max_h + 20.0
        legend_svg, legend_h = self.render_legend(content_w, legend_y)
        total_h = legend_y + legend_h + 18.0

        # HybridDNN 风格暖金透明视锥光束 + 双朱红虚线与四角锚点（严禁使用 node__/edge__ 前缀）
        zoom_cones: list[str] = []
        zoom_lines: list[str] = []
        for inst_names, ep in expand_panels:
            for name in inst_names:
                if name not in main_panel.boxes:
                    continue
                b = main_panel.boxes[name]
                x1 = main_panel.panel_x + 10 * b.right
                y0 = main_panel.panel_y + 10 * b.y
                y1 = main_panel.panel_y + 10 * b.bottom
                px0, py0, py1 = ep.panel_x, ep.panel_y, ep.panel_y + ep.panel_h
                zoom_cones.append(
                    f'<polygon id="{self.uid(f"zoom_cone_{name}")}" '
                    f'points="{x1:.1f},{y0:.1f} {px0:.1f},{py0:.1f} {px0:.1f},{py1:.1f} {x1:.1f},{y1:.1f}" '
                    'fill="url(#grad_zoom_frustum)"/>'
                )
                zoom_lines.append(
                    f'<line id="{self.uid(f"zoom_top_{name}")}" x1="{x1:.1f}" y1="{y0:.1f}" x2="{px0:.1f}" y2="{py0:.1f}" '
                    f'stroke="{ZOOM_COLOR}" stroke-width="1.55" stroke-dasharray="5.5,3.8" stroke-linecap="round"/>'
                    f'<line id="{self.uid(f"zoom_bot_{name}")}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{px0:.1f}" y2="{py1:.1f}" '
                    f'stroke="{ZOOM_COLOR}" stroke-width="1.55" stroke-dasharray="5.5,3.8" stroke-linecap="round"/>'
                    f'<circle cx="{x1:.1f}" cy="{y0:.1f}" r="2.4" fill="#FFFDF6" stroke="{ZOOM_COLOR}" stroke-width="1.25"/>'
                    f'<circle cx="{x1:.1f}" cy="{y1:.1f}" r="2.4" fill="#FFFDF6" stroke="{ZOOM_COLOR}" stroke-width="1.25"/>'
                    f'<circle cx="{px0:.1f}" cy="{py0:.1f}" r="2.4" fill="#FFFDF6" stroke="{ZOOM_COLOR}" stroke-width="1.25"/>'
                    f'<circle cx="{px0:.1f}" cy="{py1:.1f}" r="2.4" fill="#FFFDF6" stroke="{ZOOM_COLOR}" stroke-width="1.25"/>'
                )

        body_parts: list[str] = []
        main_svg = self.render_panel(main_panel)
        body_parts.extend(main_svg)
        body_parts.extend(zoom_cones)
        for _, ep in expand_panels:
            ep_svg = self.render_panel(ep)
            body_parts.extend(ep_svg)
        body_parts.extend(zoom_lines)

        return (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{math.ceil(content_w)}" height="{math.ceil(total_h)}" '
            f'viewBox="0 0 {content_w:.1f} {total_h:.1f}">\n'
            f'<rect width="{content_w:.1f}" height="{total_h:.1f}" fill="#FFFFFF"/>\n'
            + self.draw_defs()
            + "\n"
            + "\n".join(body_parts)
            + "\n"
            + legend_svg
            + "\n</svg>\n"
        )


class Parser(argparse.ArgumentParser):
    def format_help(self):
        return super().format_help().replace("usage:", "用法：", 1)

    def error(self, message: str) -> None:
        self.exit(2, "参数无效，请使用 --help 查看用法。\n")


def main() -> int:
    parser = Parser(description=__doc__, add_help=False, usage="%(prog)s --raw 文件 [选项]")
    parser._optionals.title = "选项"
    parser.add_argument("-h", "--help", action="help", help="显示帮助并退出")
    parser.add_argument(
        "--raw", required=True, type=Path, metavar="文件", help="原始结构文件（ir_raw.json）"
    )
    parser.add_argument(
        "--annotations", type=Path, metavar="文件", help="语义标注文件（ir_annotations.json）"
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        metavar="文件",
        default=Path("arch.svg"),
        help="输出 SVG 文件路径（默认 arch.svg）",
    )
    parser.add_argument(
        "--map", type=Path, metavar="文件", help="旁表路径，默认在图文件同目录生成 diagram_map.json"
    )
    parser.add_argument(
        "--dot-out", type=Path, metavar="文件", help="兼容旧参数（当前为纯矢量 SVG 引擎，已忽略）"
    )
    args = parser.parse_args()

    try:
        raw = json.loads(args.raw.read_text(encoding="utf-8"))
        ann = (
            json.loads(args.annotations.read_text(encoding="utf-8"))
            if args.annotations
            else {"raw_digest": raw["raw_digest"]}
        )
        renderer = OrthogonalSvgRenderer(raw, ann, args.output)
        svg = renderer.build_svg()
        mapping_path = args.map or args.output.with_name("diagram_map.json")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        mapping_path.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(svg, encoding="utf-8")
        mapping_path.write_text(
            json.dumps(renderer.mapping, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if args.dot_out:
            print(
                "提示：当前已升级为纯矢量正交 SVG 渲染引擎，不再生成 Graphviz .dot 文件。", file=sys.stderr
            )
        print(f"已生成架构图 {args.output} 和旁表 {mapping_path}")
    except OSError as exc:
        print(f"文件访问失败 {exc.filename}，错误码 {exc.errno}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"文件格式错误，第 {exc.lineno} 行第 {exc.colno} 列", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"渲染失败，{exc}", file=sys.stderr)
        return 1
    except (KeyError, TypeError, AttributeError) as exc:
        print(f"结构字段缺失或类型错误 {exc.args[0] if isinstance(exc, KeyError) else ''}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
