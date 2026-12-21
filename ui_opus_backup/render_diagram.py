#!/usr/bin/env python3
"""Opus 视觉方案：出版级正交矢量 SVG 架构图渲染引擎。

设计语汇（融合 SCARF 低饱和度学术配色与 HybridDNN 并排放大钻取）：
  - 暖纸画布 + 双层描边芯片面板 + 贴边顶栏标签徽章；
  - 按主导功能着色的半透明分区底框（groups）与强调色标签胶囊；
  - "芯片卡片"模块：柔和叠层投影、强调色顶栏（衬线粗体职责名）、等宽实例名；
  - 集中互联脊柱（interconnect）内嵌总线梯装饰；
  - 精密正交走线：跨越留白、斜切箭头、源端焊点环、经典位宽斜杠与不压线标签；
  - HybridDNN 风格双红虚线视锥 + 极轻暖色半透明放大楔形；
  - 分段式底栏图例：功能色块 / 信号线型 / Hidden globals 负载计数。

图内文本严格使用英文 ASCII，不含顶部主标题；代码注释、docstring 与终端输出使用简体中文。
输出 SVG 仅使用标准矢量图元（矩形、路径、圆、渐变、标记），不依赖任何滤镜，
可在 Inkscape / Chrome / PDF / LibreOffice 之间高保真迁移。
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from routing import Router, bounds, intersects

# ---------------------------------------------------------------------------
# 一、基础工具：摘要校验、文本清洗、网络判别
# ---------------------------------------------------------------------------

RE_NON_ASCII = re.compile(r"[^\x20-\x7E]")
RE_CONTROL = re.compile(
    r"(^|_)(clk|clock|rst|reset|en|enable|ctrl|sel|start|done|req|ack|we|re|cs)n?(_|$|\d)",
    re.I,
)
RE_READY = re.compile(r"(^|_)(ready|rdy|backpressure|r\d*)($|_)", re.I)
RE_VALID = re.compile(r"(^|_)(valid|vld|v\d*)($|_)", re.I)


def compute_canonical_digest(payload: dict[str, Any]) -> str:
    """按规范重算四项结构字段的 SHA-256 摘要，与 parse_verilog 的算法逐字节一致。"""
    structure = {key: payload[key] for key in ("schema_version", "top_module", "modules", "scopes")}
    canonical = json.dumps(structure, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )
    return "sha256:" + hashlib.sha256(canonical).hexdigest()


def esc(value: Any) -> str:
    """转义 SVG XML 文本。"""
    return html.escape(str(value), quote=True)


def clean_en(text: Any, fallback: str = "") -> str:
    """确保图内文本仅包含可读英文 ASCII 字符，不含任何中文或全角标点。"""
    fallback = RE_NON_ASCII.sub("", str(fallback))
    if not text:
        return fallback
    s = str(text).replace("\u00b7", "-").replace("\u2014", "-").replace("\u2013", "-")
    s = RE_NON_ASCII.sub("", s)
    s = re.sub(r"\s+", " ", s).strip(" -_/|")
    return s if s else fallback


def num(v: Any) -> str:
    """把数值压缩成紧凑的坐标字符串（最多保留两位小数，去掉多余的 0）。"""
    if isinstance(v, int):
        return str(v)
    s = f"{float(v):.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def is_ready_net(net: str) -> bool:
    return bool(RE_READY.search(net))


def is_valid_net(net: str) -> bool:
    return bool(RE_VALID.search(net))


def is_control_net(net: str) -> bool:
    if is_ready_net(net) or is_valid_net(net):
        return False
    return bool(RE_CONTROL.search(net))


# ---------------------------------------------------------------------------
# 二、字体系与文本度量（离线标定的逐字符宽度表，仅依赖标准库）
# ---------------------------------------------------------------------------

# 衬线标题：C059（Century Schoolbook 风格，真正竖排数字），回退到各平台常见学术衬线。
FONT_SERIF = (
    "C059, Century Schoolbook, New Century Schoolbook, Georgia, Liberation Serif, DejaVu Serif, serif"
)
# 现代无衬线：Inter（本机可用），回退到与 Arial 度量兼容的 Liberation Sans。
FONT_SANS = "Inter, Liberation Sans, Arial, Helvetica Neue, DejaVu Sans, sans-serif"
# 等宽：用于 RTL 实例名，强化"工程标识符"语感。
FONT_MONO = "Cascadia Mono, Liberation Mono, DejaVu Sans Mono, monospace"

# ASCII 32..126 逐字符宽度（单位 em），取自 Inter SemiBold 与 Liberation Sans Bold 的较大值。
_W_SANS600 = tuple(
    float(v)
    for v in (
        "0.278 0.333 0.523 0.644 0.65 1.004 0.722 0.326 0.373 0.373 0.54 0.673 0.319 0.465 0.319 0.379 "
        "0.66 0.556 0.623 0.636 0.666 0.612 0.64 0.576 0.64 0.64 0.333 0.333 0.673 0.673 0.673 0.611 "
        "0.999 0.728 0.722 0.737 0.722 0.667 0.611 0.778 0.746 0.278 0.58 0.722 0.611 0.922 0.759 0.778 "
        "0.667 0.778 0.722 0.667 0.66 0.736 0.728 1.02 0.72 0.713 0.652 0.373 0.379 0.373 0.584 0.556 "
        "0.351 0.574 0.624 0.583 0.624 0.591 0.389 0.625 0.612 0.278 0.278 0.569 0.278 0.9 0.612 0.611 "
        "0.624 0.624 0.397 0.556 0.353 0.612 0.587 0.839 0.569 0.588 0.566 0.455 0.359 0.455 0.673"
    ).split()
)
# 常规无衬线宽度（图例辅助文字等）。
_W_SANS400 = tuple(
    float(v)
    for v in (
        "0.281 0.288 0.466 0.633 0.642 0.982 0.667 0.3 0.365 0.365 0.501 0.662 0.288 0.46 0.288 0.36 "
        "0.631 0.556 0.61 0.618 0.646 0.593 0.62 0.566 0.619 0.62 0.288 0.302 0.662 0.662 0.662 0.556 "
        "1.015 0.69 0.667 0.73 0.722 0.667 0.611 0.778 0.743 0.278 0.571 0.672 0.565 0.903 0.753 0.778 "
        "0.667 0.778 0.722 0.667 0.646 0.744 0.69 0.985 0.682 0.679 0.629 0.365 0.36 0.365 0.471 0.556 "
        "0.333 0.562 0.612 0.571 0.612 0.583 0.37 0.613 0.591 0.242 0.242 0.549 0.242 0.876 0.591 0.6 "
        "0.612 0.612 0.376 0.528 0.327 0.591 0.562 0.818 0.546 0.562 0.552 0.426 0.333 0.426 0.662"
    ).split()
)
# 衬线粗体宽度（C059 Bold）。
_W_SERIF700 = tuple(
    float(v)
    for v in (
        "0.287 0.296 0.333 0.574 0.574 0.833 0.852 0.241 0.389 0.389 0.5 0.606 0.278 0.333 0.278 0.278 "
        "0.574 0.574 0.574 0.574 0.574 0.574 0.574 0.574 0.574 0.574 0.278 0.278 0.606 0.606 0.606 0.5 "
        "0.747 0.759 0.778 0.778 0.833 0.759 0.722 0.833 0.87 0.444 0.648 0.815 0.722 0.981 0.833 0.833 "
        "0.759 0.833 0.815 0.667 0.722 0.833 0.759 0.981 0.722 0.722 0.667 0.389 0.606 0.389 0.606 0.5 "
        "0.333 0.611 0.648 0.556 0.667 0.574 0.389 0.611 0.685 0.37 0.352 0.667 0.352 0.963 0.685 0.611 "
        "0.667 0.648 0.519 0.5 0.426 0.685 0.611 0.889 0.611 0.611 0.537 0.389 0.606 0.389 0.606"
    ).split()
)
_TABLES = {"sans600": _W_SANS600, "sans400": _W_SANS400, "serif700": _W_SERIF700}
_MONO_EM = 0.61


def text_width(text: str, size: float, kind: str = "sans600", spacing: float = 0.0) -> float:
    """估算英文文本在给定字号下的像素宽度；等宽字体按固定字宽计算。"""
    if kind == "mono":
        return len(text) * _MONO_EM * size + spacing * len(text)
    table = _TABLES[kind]
    total = 0.0
    for ch in text:
        code = ord(ch)
        total += table[code - 32] if 32 <= code < 127 else 0.7
    return total * size + spacing * len(text)


def mix(c1: str, c2: str, t: float) -> str:
    """线性混色：t=0 取 c1，t=1 取 c2。"""

    def rgb(h: str) -> tuple[int, int, int]:
        h = h.lstrip("#")
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    a, b = rgb(c1), rgb(c2)
    out = [round(a[i] + (b[i] - a[i]) * t) for i in range(3)]
    return "#{:02X}{:02X}{:02X}".format(*out)


# ---------------------------------------------------------------------------
# 三、设计令牌：功能配色、面板主题、线型
# ---------------------------------------------------------------------------

CAT_ORDER = ("compute", "storage", "control", "io", "interconnect", "zoom", "default")
CAT_LABEL = {
    "compute": "Compute",
    "storage": "Storage",
    "control": "Control",
    "io": "IO / Peripheral",
    "interconnect": "Interconnect",
    "zoom": "Zoom-In",
    "default": "Module",
}
# 每个功能类别：顶栏亮端 accent、暗端 deep、卡片本体渐变 body_top→body_bot、卡片边框 border。
CAT_STYLE: dict[str, dict[str, str]] = {
    "compute": {
        "accent": "#3D72A3",
        "deep": "#2C5B87",
        "body_top": "#F4F9FF",
        "body_bot": "#DEECFB",
        "border": "#9BBBD8",
    },
    "storage": {
        "accent": "#4A8667",
        "deep": "#367050",
        "body_top": "#F4FAF0",
        "body_bot": "#DFF0D6",
        "border": "#A3C7AE",
    },
    "control": {
        "accent": "#B96631",
        "deep": "#9C4E1E",
        "body_top": "#FEF5ED",
        "body_bot": "#FAE3D2",
        "border": "#DDB18D",
    },
    "io": {
        "accent": "#6959A0",
        "deep": "#524485",
        "body_top": "#F6F2FC",
        "body_bot": "#E8DFF7",
        "border": "#B5A8D9",
    },
    "interconnect": {
        "accent": "#4B5D72",
        "deep": "#37475A",
        "body_top": "#F5F7F9",
        "body_bot": "#E4E9EF",
        "border": "#9FAEBE",
    },
    "zoom": {
        "accent": "#AE7017",
        "deep": "#8D590B",
        "body_top": "#FFF9EA",
        "body_bot": "#FCEDC6",
        "border": "#D5A64C",
    },
    "default": {
        "accent": "#5E6E80",
        "deep": "#495767",
        "body_top": "#F8F9FA",
        "body_bot": "#EAEDF0",
        "border": "#AEB8C3",
    },
}

PAPER = "#FAF8F2"  # 暖纸画布
PANEL_RX = 16.0  # 面板圆角
CARD_RX = 8.0  # 卡片圆角
ZOOM_RED = "#C23B2E"  # 双红虚线视锥

# 主芯片面板与暖色展开面板的主题令牌。
THEME_MAIN: dict[str, str] = {
    "grad_id": "panel_main",
    "top": "#FCFDFE",
    "bot": "#ECEFF4",
    "border": "#2E4257",
    "inner": "#C8D3DF",
    "zone_base": "#FBFCFD",
    "halo": "#F6F8FB",
    "pad_ring": "#FFFFFF",
    "tab_grad": "tab_main",
    "tab_top": "#3B5067",
    "tab_bot": "#2A3C50",
    "tab_dot": "#8CC0E8",
    "tab_tag": "#C7D6E4",
}
THEME_EXPAND: dict[str, str] = {
    "grad_id": "panel_expand",
    "top": "#FFFBEF",
    "bot": "#F9EDCF",
    "border": "#996413",
    "inner": "#E3C482",
    "zone_base": "#FFFAEC",
    "halo": "#FDF5DF",
    "pad_ring": "#FFFDF7",
    "tab_grad": "tab_expand",
    "tab_top": "#A26B18",
    "tab_bot": "#7F4F0B",
    "tab_dot": "#F4C878",
    "tab_tag": "#F4DDB0",
}

# 信号线型：主色、标签色、线宽、虚线样式、箭头类型、线帽。
WIRE: dict[str, dict[str, Any]] = {
    "data": {"color": "#243447", "label": "#1D2C3E", "width": 1.6, "dash": "", "marker": "data", "cap": "butt"},
    "bus": {"color": "#243447", "label": "#1D2C3E", "width": 2.5, "dash": "", "marker": "bus", "cap": "butt"},
    "ready": {"color": "#187AA3", "label": "#0F5F84", "width": 1.65, "dash": "", "marker": "ready", "cap": "butt"},
    "ctrl": {"color": "#6A3CB5", "label": "#552C99", "width": 1.65, "dash": "5.5,3.6", "marker": "ctrl", "cap": "round"},
    "bidir": {"color": "#2A6FAE", "label": "#1D598F", "width": 1.7, "dash": "", "marker": "bidir", "cap": "butt"},
}


def svg_text(
    x: float,
    y: float,
    text: str,
    size: float,
    fill: str,
    font: str = FONT_SANS,
    weight: int = 400,
    anchor: str = "middle",
    spacing: float = 0.0,
    opacity: float | None = None,
) -> str:
    """生成单个 <text> 元素，内容强制清洗为纯英文 ASCII。"""
    attrs = [
        f'x="{num(x)}"',
        f'y="{num(y)}"',
        f'text-anchor="{anchor}"',
        f'font-family="{font}"',
        f'font-size="{num(size)}"',
        f'font-weight="{weight}"',
        f'fill="{fill}"',
    ]
    if spacing:
        attrs.append(f'letter-spacing="{num(spacing)}"')
    if opacity is not None:
        attrs.append(f'fill-opacity="{num(opacity)}"')
    return f'<text {" ".join(attrs)}>{esc(clean_en(text, "?"))}</text>'


# ---------------------------------------------------------------------------
# 四、语义校验：摘要、边唯一归属、总线同向同端点、分组去重
# ---------------------------------------------------------------------------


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


# ---------------------------------------------------------------------------
# 五、数据模型
# ---------------------------------------------------------------------------


@dataclass
class Box:
    """模块卡片：对应一个实例。"""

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
    """待绘制的连线：直画边或折叠总线。"""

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
    """单个面板的布局结果。"""

    scope: str
    is_expand: bool
    theme: dict[str, str]
    boxes: dict[str, Box]
    edges: list[RenderEdge]
    panel_x: float = 0.0
    panel_y: float = 0.0
    panel_w: int = 400
    panel_h: int = 240


# ---------------------------------------------------------------------------
# 六、渲染器
# ---------------------------------------------------------------------------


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

    # ---- 标识与信息解析 ---------------------------------------------------

    def uid(self, base: str) -> str:
        """生成全图唯一的 ASCII 标识符。"""
        stem = re.sub(r"[^A-Za-z0-9_]", "_", base)
        result = stem
        n = 1
        while result in self.used_ids:
            n += 1
            result = f"{stem}_{n}"
        self.used_ids.add(result)
        return result

    def resolve_instance_info(self, module_type: str, inst_name: str) -> tuple[str, str]:
        """解析实例的功能类别与职责副标题（角色名）。"""
        info = dict(self.ann.get("module_defaults", {}).get(module_type, {}))
        info.update(self.ann.get("instance_overrides", {}).get(inst_name, {}))
        cat = str(info.get("category") or "default")
        if cat not in CAT_STYLE or cat == "zoom":
            cat = "default"
        sub = clean_en(info.get("role") or info.get("summary")) or clean_en(module_type, "Module")
        if len(sub) > 22:
            sub = clean_en(module_type, module_type)
        return cat, sub

    def collect_scope_edges(self, scope: str) -> list[RenderEdge]:
        """归档当前作用域的边：隐藏全局信号、折叠总线、直画边与线型判定。"""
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

    # ---- 自动布局 ---------------------------------------------------------

    def fabric_layout(self, boxes, edges, degree):
        """识别集中互联，按双向通道数量及主从关系排列两侧实例（双侧纵列总线脊柱）。"""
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

    def layout_panel(self, scope: str, is_expand: bool) -> PanelLayout:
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
            is_expand,
            THEME_EXPAND if is_expand else THEME_MAIN,
            boxes,
            edges,
            panel_w=w * 10,
            panel_h=h * 10,
        )

    # ---- SVG 定义（渐变与箭头标记） --------------------------------------

    @staticmethod
    def _marker(mid: str, color: str, kind: str) -> str:
        """生成尺寸固定（userSpaceOnUse）的斜切箭头标记，避免随线宽漂移。"""
        if kind == "bus":
            w, h, pts, refx = 11.2, 10.0, "0,0 11.2,5 0,10 2.8,5", 11.2
        elif kind == "thin":
            w, h, pts, refx = 9.4, 8.4, "0,0 9.4,4.2 0,8.4 2.3,4.2", 9.4
        else:  # 双向起端：箭头尖端位于路径起点并指向外侧
            w, h, pts, refx = 9.4, 8.4, "9.4,0 0,4.2 9.4,8.4 7.1,4.2", 0.0
        return (
            f'<marker id="{mid}" viewBox="0 0 {num(w)} {num(h)}" refX="{num(refx)}" refY="{num(h / 2)}" '
            f'markerUnits="userSpaceOnUse" markerWidth="{num(w)}" markerHeight="{num(h)}" orient="auto">'
            f'<polygon points="{pts}" fill="{color}"/></marker>'
        )

    def draw_defs(self) -> str:
        """定义面板渐变、卡片渐变、面板标签渐变与全部箭头标记（零滤镜，跨渲染器兼容）。"""
        defs = ["<defs>"]
        for theme in (THEME_MAIN, THEME_EXPAND):
            defs.append(
                f'<linearGradient id="{theme["grad_id"]}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{theme["top"]}"/>'
                f'<stop offset="1" stop-color="{theme["bot"]}"/></linearGradient>'
            )
            defs.append(
                f'<linearGradient id="{theme["tab_grad"]}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{theme["tab_top"]}"/>'
                f'<stop offset="1" stop-color="{theme["tab_bot"]}"/></linearGradient>'
            )
        for cat in CAT_ORDER:
            if cat not in self.used_categories:
                continue
            st = CAT_STYLE[cat]
            defs.append(
                f'<linearGradient id="body_{cat}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{st["body_top"]}"/>'
                f'<stop offset="1" stop-color="{st["body_bot"]}"/></linearGradient>'
            )
            defs.append(
                f'<linearGradient id="head_{cat}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{st["accent"]}"/>'
                f'<stop offset="1" stop-color="{st["deep"]}"/></linearGradient>'
            )
        defs.append(
            '<linearGradient id="cone_grad" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="#E28A33" stop-opacity="0.03"/>'
            '<stop offset="1" stop-color="#E28A33" stop-opacity="0.10"/></linearGradient>'
        )
        defs.append(self._marker("arr_data", WIRE["data"]["color"], "thin"))
        defs.append(self._marker("arr_bus", WIRE["bus"]["color"], "bus"))
        defs.append(self._marker("arr_ready", WIRE["ready"]["color"], "thin"))
        defs.append(self._marker("arr_ctrl", WIRE["ctrl"]["color"], "thin"))
        defs.append(self._marker("arr_bidir_end", WIRE["bidir"]["color"], "thin"))
        defs.append(self._marker("arr_bidir_start", WIRE["bidir"]["color"], "thin_start"))
        defs.append("</defs>")
        return "".join(defs)

    # ---- 面板标签与分组徽章度量 -------------------------------------------

    def panel_tab(self, scope: str, is_expand: bool) -> dict[str, Any]:
        """计算贴面板顶边的标签徽章几何（面板局部像素坐标）。"""
        name = clean_en(scope, "Scope")
        tag = "Expanded View" if is_expand else "Top Level"
        name_size = 13.2
        tag_size = 9.2
        tag_spacing = 0.6
        nw = text_width(name, name_size, "serif700")
        tw = text_width(tag, tag_size, "sans600", spacing=tag_spacing)
        h = 27.0
        pad = 12.0
        dot_gap = 9.0
        sep_x = pad + 6.6 + dot_gap + nw + 10.0
        w = sep_x + 8.0 + tw + pad + 1.0
        return {
            "x": 16.0,
            "y": -h / 2.0,
            "w": w,
            "h": h,
            "name": name,
            "name_size": name_size,
            "tag": tag,
            "tag_size": tag_size,
            "tag_spacing": tag_spacing,
            "sep_x": sep_x,
            "dot_x": pad + 6.6,
            "name_x": pad + 6.6 + dot_gap,
        }

    @staticmethod
    def dominant_category(members: list[Box]) -> str:
        """按成员数量选出分组的主导功能类别（中性色在平局时不占优），驱动分区色与徽章色。"""
        counts: dict[str, int] = defaultdict(int)
        for b in members:
            counts["zoom" if b.highlighted else b.category] += 1

        def rank(item: tuple[str, int]):
            cat, n = item
            return (n, 0 if cat in ("default", "zoom") else 1)

        return max(counts.items(), key=rank)[0]

    # ---- 面板渲染 ---------------------------------------------------------

    def render_panel(self, panel: PanelLayout) -> list[str]:
        """绘制单个面板：面板底板 → 分区底框 → 边界焊盘 → 走线 → 卡片 → 覆盖徽章。"""
        scope, boxes, T = panel.scope, panel.boxes, panel.theme
        W, H = panel.panel_w, panel.panel_h
        w, h = W // 10, H // 10
        router = Router(w, h)
        self.mapping["scopes"].append(scope)
        out: list[str] = []
        out.append(
            f'<g id="{self.uid("panel_" + scope)}" transform="translate({num(panel.panel_x)},{num(panel.panel_y)})">'
        )

        # 1) 面板投影（两层无滤波偏移矩形）+ 渐变底板 + 内缩细描边（双层框质感）
        out.append(
            '<g class="panel-shadow">'
            f'<rect x="2" y="5.5" width="{W}" height="{H}" rx="{num(PANEL_RX)}" fill="#152539" fill-opacity="0.065"/>'
            f'<rect x="0.8" y="2.4" width="{W}" height="{H}" rx="{num(PANEL_RX)}" fill="#152539" fill-opacity="0.06"/>'
            "</g>"
        )
        out.append(
            f'<rect width="{W}" height="{H}" rx="{num(PANEL_RX)}" fill="url(#{T["grad_id"]})" '
            f'stroke="{T["border"]}" stroke-width="1.8"/>'
        )
        out.append(
            f'<rect x="5" y="5" width="{W - 10}" height="{H - 10}" rx="{num(PANEL_RX - 4.5)}" fill="none" '
            f'stroke="{T["inner"]}" stroke-width="1"/>'
        )

        # 2) 面板顶栏标签：占用顶部网格，防止走线从标签下方穿过
        tab = self.panel_tab(scope, panel.is_expand)
        router.obstacle((1, -2, math.ceil((tab["x"] + tab["w"]) / 10) + 1, 1))

        # 3) 模块框整体登记为布线障碍
        for b in boxes.values():
            router.obstacle((b.x, b.y, b.right, b.bottom))

        # 4) 高亮放大卡片的暖色光环（画在连线之下，避免压住入线箭头）
        for b in boxes.values():
            if b.highlighted:
                x, y, bw, bh = b.x * 10, b.y * 10, b.w * 10, b.h * 10
                out.append(
                    f'<rect x="{num(x - 4.6)}" y="{num(y - 4.6)}" width="{num(bw + 9.2)}" height="{num(bh + 9.2)}" '
                    f'rx="{num(CARD_RX + 4.2)}" fill="none" stroke="#E0AC50" stroke-width="2.2" stroke-opacity="0.7"/>'
                )

        # 5) 功能分组底框（着色半透明分区）+ 记录徽章几何
        pills: list[dict[str, Any]] = []
        for group in self.ann.get("groups", []):
            if group["scope"] != scope:
                continue
            members = [boxes[name] for name in group["members"]]
            x0, y0, x1, y1 = bounds([(b.x, b.y) for b in members] + [(b.right, b.bottom) for b in members])
            fx, fy, fr, fb = x0 - 1, y0 - 4, x1 + 1, y1 + 1
            router.frame(fx, fy, fr, fb)
            label = clean_en(group.get("label"), "Group")
            dom = self.dominant_category(members)
            accent = CAT_STYLE[dom]["accent"]
            fill = mix(T["zone_base"], accent, 0.055)
            stroke = mix(T["zone_base"], accent, 0.36)
            out.append(
                f'<rect x="{fx * 10}" y="{fy * 10}" width="{(fr - fx) * 10}" height="{(fb - fy) * 10}" '
                f'rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.15"/>'
            )
            # 标签胶囊：等宽内边距 + 衬线粗体白字，宽度自适应分组框
            fw_px = (fr - fx) * 10
            size = 11.6
            tw = text_width(label, size, "serif700")
            if tw + 26 > fw_px - 10:
                size = max(8.4, size * (fw_px - 10 - 26) / max(tw, 1.0))
                tw = text_width(label, size, "serif700")
            pw_grid = (tw + 24.0) / 10.0
            pills.append(
                {
                    "label": label,
                    "dom": dom,
                    "size": size,
                    "x": fx + 0.9,
                    "y": fy - 0.9,
                    "w": pw_grid,
                    "h": 1.8,
                }
            )
            router.obstacle((fx, fy - 1, fx + 0.9 + pw_grid, fy + 1))

        # 6) 边界端口：焊盘圆点 + 面板内侧引脚标签（单独登记为 boundary 节点组）
        pins: dict[tuple[int, str], list[tuple[RenderEdge, int]]] = defaultdict(list)
        for edge in panel.edges:
            for index, ep in enumerate((edge.from_ep, edge.to_ep)):
                if ep["kind"] != "boundary":
                    continue
                other = (edge.to_ep, edge.from_ep)[index]
                b = boxes.get(other["instance"])
                right = b.cx > w / 2 if b and b.cx != w / 2 else bool(index)
                pins[(w if right else 0, other["instance"])].append((edge, index))
        endpoints: dict[tuple[str, int], tuple[int, int]] = {}
        slots: dict[int, set[int]] = defaultdict(set)
        pin_groups: dict[str, list[str]] = defaultdict(list)
        annotated = self.ann.get("edge_labels", {})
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
                wt = WIRE[edge.style_kind]
                color = wt["color"]
                label = (
                    edge.label
                    if edge.kind == "bus_group" or edge.eid in annotated
                    else (edge.from_ep, edge.to_ep)[index]["port"]
                )
                if edge.width_label and (edge.kind == "bus_group" or edge.eid in annotated):
                    label += " " + edge.width_label
                label = clean_en(label, "?")
                max_span = 15.0
                if name in boxes:
                    max_span = min(max_span, abs(x - boxes[name].cx) - boxes[name].w / 2 - 0.8)
                if max_span <= 1.2:
                    raise ValueError(f"{name} 与芯片边界间距不足，无法布置引脚")
                size = 12.4
                tw = text_width(label, size, "sans600") / 10.0
                if tw + 0.4 > max_span:
                    size = max(7.6, size * (max_span - 0.4) / max(tw, 0.1))
                    tw = text_width(label, size, "sans600") / 10.0
                span = tw + 0.25
                # 标签压在走线上方（经典引脚标注位），避让矩形同步上移，防止后续走线切过文字
                router.obstacle((w - span if x else 0, y - 1.75, w if x else span, y - 0.4))
                key = "inout" if edge.bidirectional else ("output" if index else "input")
                px_c, py_c = x * 10, y * 10
                tx = px_c - 9.6 if x else px_c + 9.6
                pin_groups[key].append(
                    f'<circle cx="{px_c}" cy="{py_c}" r="4.5" fill="{color}" stroke="{T["pad_ring"]}" stroke-width="1.6"/>'
                    + svg_text(tx, py_c - 0.58 * size, label, round(size, 1), wt["label"], FONT_SANS, 600,
                               "end" if x else "start")
                )
        for key, shapes in pin_groups.items():
            uid = self.uid(f"node__{scope}__{scope}__{key}")
            out.append(f'<g id="{uid}">' + "".join(shapes) + "</g>")
            self.mapping["nodes"].append(
                dict(svg_id=uid, scope=scope, instance=scope, module=scope, kind="boundary")
            )

        # 7) 布线：先排布距离最近的连线，再为同一实例对分配平行通道
        def order(e: RenderEdge):
            a, b = boxes.get(e.from_ep["instance"]), boxes.get(e.to_ep["instance"])
            if a is None or b is None:
                return 0, 0
            gap = max(0, a.x - b.right, b.x - a.right) + max(0, a.y - b.bottom, b.y - a.bottom)
            aligned = a.x < b.right and b.x < a.right or a.y < b.bottom and b.y < a.bottom
            return (1 if aligned else 2), gap, int(e.style_kind in ("ctrl", "ready"))

        pairs: dict[tuple[str, str], list[RenderEdge]] = defaultdict(list)
        for edge in sorted(panel.edges, key=order):
            if edge.from_ep["kind"] == edge.to_ep["kind"] == "instance":
                pairs[tuple(sorted((edge.from_ep["instance"], edge.to_ep["instance"])))].append(edge)
        preferred: dict[str, tuple[int, int]] = {}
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
        paths: dict[str, list[tuple[int, int]]] = {}
        for e in sorted(panel.edges, key=order):
            a, b = (
                endpoints.get((e.eid, i), boxes.get(ep["instance"]))
                for i, ep in enumerate([e.from_ep, e.to_ep])
            )
            try:
                paths[e.eid] = router.route(a, b, preferred.get(e.eid))
            except ValueError as err:
                raise ValueError(f"{e.eid}（{e.label}）{err}") from err

        # 8) 走线绘制：跨越留白路径 + 主线 + 源端焊点环 + 位宽斜杠与标签
        def route_len(e: RenderEdge) -> int:
            return sum(
                abs(a[0] - b[0]) + abs(a[1] - b[1]) for a, b in zip(paths[e.eid], paths[e.eid][1:])
            )

        for e in sorted(panel.edges, key=route_len):
            points = paths[e.eid]
            d = "M " + " L ".join(f"{10 * x},{10 * y}" for x, y in points)
            wt = WIRE[e.style_kind]
            color, sw, dash = wt["color"], wt["width"], wt["dash"]
            is_bus = e.style_kind == "bus"
            marker = "bidir_end" if e.bidirectional else wt["marker"]
            start = ' marker-start="url(#arr_bidir_start)"' if e.bidirectional else ""
            dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
            uid = self.uid(f"edge__{scope}__{e.eid.split('::')[-1]}")
            parts = [f'<g id="{uid}">']
            parts.append(
                f'<path d="{d}" fill="none" stroke="{T["halo"]}" stroke-width="{num(sw + 4.6)}" '
                f'stroke-linejoin="round" stroke-linecap="butt" class="crossing-gap"/>'
            )
            parts.append(
                f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{num(sw)}" stroke-linejoin="round" '
                f'stroke-linecap="{wt["cap"]}"{dash_attr}{start} marker-end="url(#arr_{marker})"/>'
            )
            if e.from_ep["kind"] == "instance" and not e.bidirectional:
                sx, sy = points[0]
                ring_r = 3.2 if is_bus else 2.5
                ring_sw = 1.5 if is_bus else 1.25
                parts.append(
                    f'<circle cx="{10 * sx}" cy="{10 * sy}" r="{num(ring_r)}" fill="#FFFFFF" '
                    f'stroke="{color}" stroke-width="{num(ring_sw)}"/>'
                )
            if e.from_ep["kind"] == e.to_ep["kind"] == "instance":
                label = e.label + (" " + e.width_label if e.width_label else "")
                place = None
                size = 12.4
                rotated = False
                for size in (12.4, 11.4, 10.4, 9.6, 8.8):
                    wpx = text_width(label, size, "sans600") + 2.4
                    place = router.label(points, wpx / 10.0, bool(e.width_label), gap=1.16)
                    if place:
                        break
                if not place:
                    # 密集竖向并行线允许沿线竖排，文字仍是可编辑的 SVG 文本。
                    for size in (12.4, 11.4, 10.4, 9.6, 8.8):
                        place = router.vertical_label(
                            points, text_width(label, size, "sans600") / 10.0 + 0.5
                        )
                        if place:
                            rotated = True
                            break
                if place:
                    cx, cy, ax_, ay_, _horizontal = place
                    if e.width_label:
                        sx, sy = ax_ * 10, ay_ * 10
                        hw = 5.0 if is_bus else 4.4
                        tick_sw = 2.1 if is_bus else 1.8
                        parts.append(
                            f'<line x1="{num(sx - hw)}" y1="{num(sy + hw)}" x2="{num(sx + hw)}" y2="{num(sy - hw)}" '
                            f'stroke="{T["halo"]}" stroke-width="4.8" stroke-linecap="round"/>'
                        )
                        parts.append(
                            f'<line x1="{num(sx - hw)}" y1="{num(sy + hw)}" x2="{num(sx + hw)}" y2="{num(sy - hw)}" '
                            f'stroke="{color}" stroke-width="{num(tick_sw)}" stroke-linecap="round"/>'
                        )
                    if rotated:
                        parts.append(
                            f'<g transform="translate({num(cx * 10)},{num(cy * 10)}) rotate(-90)">'
                            + svg_text(0, 0.36 * size, label, round(size, 1), wt["label"], FONT_SANS, 600)
                            + "</g>"
                        )
                    else:
                        parts.append(
                            svg_text(cx * 10, cy * 10 + 0.36 * size, label, round(size, 1), wt["label"],
                                     FONT_SANS, 600)
                        )
                else:
                    print(f"警告：{e.eid} 标签空间不足，完整名称保留于旁表。", file=sys.stderr)
            parts.append("</g>")
            out.extend(parts)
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

        # 9) 模块卡片：叠层投影 → 本体渐变 → 强调色顶栏 → 装饰 → 文字 → 描边
        for b in boxes.values():
            uid = self.uid(f"node__{scope}__{b.instance}")
            cat = "zoom" if b.highlighted else b.category
            st = CAT_STYLE[cat]
            x, y, bw, bh = b.x * 10, b.y * 10, b.w * 10, b.h * 10
            r = CARD_RX if min(bw, bh) >= 70 else 6.0
            hh = round(bh * 0.30)
            hh = max(16, min(31, hh if bh >= 72 else min(hh, 22)))
            body_h = bh - hh
            parts = [f'<g id="{uid}">']
            # 柔和叠层投影（无滤镜：偏移半透明矩形）
            parts.append(
                '<g class="shadow">'
                f'<rect x="{num(x + 1.5)}" y="{num(y + 2.6)}" width="{bw}" height="{bh}" rx="{num(r)}" '
                'fill="#12243A" fill-opacity="0.11"/>'
                "</g>"
            )
            parts.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="{num(r)}" fill="url(#body_{cat})"/>')
            # 顶栏：圆角上半部 + 平直下沿
            parts.append(
                f'<path d="M {num(x + r)},{y} H {num(x + bw - r)} A {num(r)},{num(r)} 0 0 1 {x + bw},{num(y + r)} '
                f'V {num(y + hh)} H {x} V {num(y + r)} A {num(r)},{num(r)} 0 0 1 {num(x + r)},{y} Z" '
                f'fill="url(#head_{cat})"/>'
            )
            # 集中互联脊柱：内嵌"总线梯"（中央虚线轨 + 等距横档 + 端点焊点）
            if cat == "interconnect" and bh >= 2.4 * bw and body_h >= 120:
                cx_ = x + bw / 2.0
                top_y = y + hh + (54.0 if body_h >= 180 else 42.0)
                bot_y = y + bh - 18.0
                if bot_y - top_y >= 40:
                    parts.append(
                        f'<line x1="{num(cx_)}" y1="{num(top_y)}" x2="{num(cx_)}" y2="{num(bot_y)}" '
                        f'stroke="{st["accent"]}" stroke-opacity="0.52" stroke-width="1.35" stroke-dasharray="2.5,5"/>'
                    )
                    rungs = []
                    yy = top_y + 9.0
                    while yy <= bot_y - 9.0:
                        rungs.append(f"M {num(cx_ - 13)},{num(yy)} H {num(cx_ + 13)}")
                        yy += 22.0
                    if rungs:
                        parts.append(
                            f'<path d="{" ".join(rungs)}" fill="none" stroke="{st["accent"]}" '
                            'stroke-opacity="0.42" stroke-width="1.35" stroke-linecap="round"/>'
                        )
                    for cy_ in (top_y, bot_y):
                        parts.append(
                            f'<circle cx="{num(cx_)}" cy="{num(cy_)}" r="2.8" fill="{st["accent"]}" fill-opacity="0.72"/>'
                        )
            # 放大卡片：内虚线框 + 顶栏展开图标
            if b.highlighted and body_h >= 44 and bw >= 80:
                parts.append(
                    f'<rect x="{num(x + 9)}" y="{num(y + hh + 9)}" width="{num(bw - 18)}" height="{num(body_h - 18)}" '
                    f'rx="{num(max(3, r - 2))}" fill="none" stroke="{st["border"]}" stroke-width="1.1" '
                    'stroke-dasharray="4,4" stroke-opacity="0.85"/>'
                )
                if hh >= 20 and bw >= 96:
                    gx, gy, s = x + bw - 15.0, y + hh / 2.0, 4.0
                    parts.append(
                        f'<path d="M {num(gx - s)},{num(gy + s)} L {num(gx + s)},{num(gy - s)} '
                        f'M {num(gx + s)},{num(gy - s)} H {num(gx + s - 2.9)} M {num(gx + s)},{num(gy - s)} V {num(gy - s + 2.9)} '
                        f'M {num(gx - s)},{num(gy + s)} H {num(gx - s + 2.9)} M {num(gx - s)},{num(gy + s)} V {num(gy + s - 2.9)}" '
                        'fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
                    )
            # 顶栏文字：职责名（衬线粗体白色）
            role = clean_en(b.subtitle, "Module")
            unit_w = text_width(role, 1.0, "serif700")
            t_avail = bw - 16 - (15 if b.highlighted and hh >= 20 and bw >= 96 else 0)
            t_size = max(8.0, min(15.2, hh * 0.60, t_avail / max(unit_w, 0.5)))
            parts.append(
                svg_text(x + bw / 2.0, y + hh / 2.0 + 0.355 * t_size, role, round(t_size, 1), "#FFFFFF",
                         FONT_SERIF, 700)
            )
            # 实例名：等宽体，位于本体区中央（高瘦脊柱卡片贴近顶栏）
            inst = clean_en(b.instance, "inst")
            i_size = max(7.6, min(12.2, (bw - 16) / max(0.61 * len(inst), 0.5), body_h * 0.34))
            if cat == "interconnect" and bh >= 2.4 * bw and body_h >= 120:
                inst_cy = y + hh + 26.0
            else:
                inst_cy = y + hh + body_h / 2.0
            parts.append(
                svg_text(x + bw / 2.0, inst_cy + 0.35 * i_size, inst, round(i_size, 1), "#40566C",
                         FONT_MONO, 500)
            )
            # 描边置于最上层，保证顶栏与本体边缘同色闭合
            if b.highlighted:
                parts.append(
                    f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="{num(r)}" fill="none" '
                    'stroke="#B9791C" stroke-width="2"/>'
                )
                parts.append(
                    f'<rect x="{num(x + 2.6)}" y="{num(y + 2.6)}" width="{num(bw - 5.2)}" height="{num(bh - 5.2)}" '
                    f'rx="{num(max(2, r - 2.6))}" fill="none" stroke="#FFFFFF" stroke-width="0.8" stroke-opacity="0.5"/>'
                )
            else:
                parts.append(
                    f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="{num(r)}" fill="none" '
                    f'stroke="{st["border"]}" stroke-width="1.25"/>'
                )
            parts.append("</g>")
            out.extend(parts)
            self.mapping["nodes"].append(
                dict(svg_id=uid, scope=scope, instance=b.instance, module=b.module, kind="instance")
            )

        # 10) 覆盖层：分组标签胶囊
        for p in pills:
            px_, py_, pw_, ph_ = p["x"] * 10, p["y"] * 10, p["w"] * 10, p["h"] * 10
            out.append(
                '<g class="group-pill">'
                f'<rect x="{num(px_ + 0.8)}" y="{num(py_ + 1.9)}" width="{num(pw_)}" height="{num(ph_)}" rx="{num(ph_ / 2)}" '
                'fill="#0F2033" fill-opacity="0.16"/>'
                f'<rect x="{num(px_)}" y="{num(py_)}" width="{num(pw_)}" height="{num(ph_)}" rx="{num(ph_ / 2)}" '
                f'fill="url(#head_{p["dom"]})" stroke="{T["pad_ring"]}" stroke-width="1.3"/>'
                + svg_text(px_ + pw_ / 2.0, py_ + ph_ / 2.0 + 0.355 * p["size"], p["label"], round(p["size"], 1),
                           "#FFFFFF", FONT_SERIF, 700)
                + "</g>"
            )

        # 11) 覆盖层：面板顶栏标签徽章
        tx0, ty0, tw_, th_ = tab["x"], tab["y"], tab["w"], tab["h"]
        out.append(
            '<g class="panel-tab">'
            f'<rect x="{num(tx0 + 0.9)}" y="{num(ty0 + 2.0)}" width="{num(tw_)}" height="{num(th_)}" rx="8" '
            'fill="#0D1D30" fill-opacity="0.20"/>'
            f'<rect x="{num(tx0)}" y="{num(ty0)}" width="{num(tw_)}" height="{num(th_)}" rx="8" '
            f'fill="url(#{T["tab_grad"]})" stroke="{T["pad_ring"]}" stroke-width="1.5"/>'
            f'<circle cx="{num(tx0 + tab["dot_x"])}" cy="{num(ty0 + th_ / 2)}" r="3.1" fill="{T["tab_dot"]}"/>'
            + svg_text(tx0 + tab["name_x"], ty0 + th_ / 2 + 0.355 * tab["name_size"], tab["name"],
                       tab["name_size"], "#FFFFFF", FONT_SERIF, 700, "start")
            + f'<line x1="{num(tx0 + tab["sep_x"])}" y1="{num(ty0 + 7)}" x2="{num(tx0 + tab["sep_x"])}" '
            f'y2="{num(ty0 + th_ - 7)}" stroke="#FFFFFF" stroke-opacity="0.3" stroke-width="1"/>'
            + svg_text(tx0 + tab["sep_x"] + 8, ty0 + th_ / 2 + 0.36 * tab["tag_size"], tab["tag"],
                       tab["tag_size"], T["tab_tag"], FONT_SANS, 600, "start", spacing=tab["tag_spacing"])
            + "</g>"
        )

        out.append("</g>")
        return out

    # ---- 底栏图例 ---------------------------------------------------------

    def render_legend(self, total_w: float, y_top: float) -> tuple[str, float]:
        """绘制分段式底栏图例：功能色块 / 信号线型 / Hidden globals 负载计数。"""
        cap_size, lbl_size = 8.4, 10.4
        cap_color, lbl_color = "#7D8EA0", "#2C4157"
        gap_cls, gap_sig, gap_chip = 13.0, 13.0, 7.0

        def caption(text_raw: str) -> tuple[str, float]:
            s = text_raw.upper()
            spacing = 1.15
            w = text_width(s, cap_size, "sans600", spacing=spacing)
            svg = svg_text(0, 0.36 * cap_size, s, cap_size, cap_color, FONT_SANS, 700, "start", spacing=spacing)
            return svg, w + 11.0

        def divider() -> tuple[str, float]:
            return '<line x1="0" y1="-8.5" x2="0" y2="8.5" stroke="#D4DDE6" stroke-width="1"/>', 23.0

        items1: list[tuple[str, float]] = [caption("Classes")]
        for cat in CAT_ORDER:
            if cat not in self.used_categories:
                continue
            st = CAT_STYLE[cat]
            label = CAT_LABEL[cat]
            lw = text_width(label, lbl_size, "sans600")
            sw = 17.0
            glyph = (
                f'<rect x="0" y="-6.2" width="{sw}" height="12.4" rx="2.6" fill="url(#body_{cat})" '
                f'stroke="{st["border"]}" stroke-width="0.9"/>'
                f'<path d="M 2.6,-6.2 H {sw - 2.6} A 2.6,2.6 0 0 1 {sw},-3.6 V -2.5 H 0 V -3.6 A 2.6,2.6 0 0 1 2.6,-6.2 Z" '
                f'fill="url(#head_{cat})"/>'
                + svg_text(sw + 5.5, 0.36 * lbl_size, label, lbl_size, lbl_color, FONT_SANS, 600, "start")
            )
            items1.append((glyph, sw + 5.5 + lw + gap_cls))

        items1.append(divider())
        items1.append(caption("Signals"))
        style_defs = [
            (
                "bus",
                "Bus",
                f'<line x1="0" y1="0" x2="25" y2="0" stroke="{WIRE["bus"]["color"]}" stroke-width="2.5"/>'
                f'<line x1="9.2" y1="4.4" x2="15.8" y2="-4.4" stroke="{WIRE["bus"]["color"]}" stroke-width="1.8" stroke-linecap="round"/>',
            ),
            (
                "data",
                "Data",
                f'<line x1="0" y1="0" x2="25" y2="0" stroke="{WIRE["data"]["color"]}" stroke-width="1.6" marker-end="url(#arr_data)"/>',
            ),
            (
                "ready",
                "Return",
                f'<line x1="0" y1="0" x2="25" y2="0" stroke="{WIRE["ready"]["color"]}" stroke-width="1.65" marker-end="url(#arr_ready)"/>',
            ),
            (
                "ctrl",
                "Control",
                f'<line x1="0" y1="0" x2="25" y2="0" stroke="{WIRE["ctrl"]["color"]}" stroke-width="1.65" stroke-dasharray="5,3.2" stroke-linecap="round" marker-end="url(#arr_ctrl)"/>',
            ),
            (
                "bidir",
                "Inout",
                f'<line x1="0" y1="0" x2="25" y2="0" stroke="{WIRE["bidir"]["color"]}" stroke-width="1.7" marker-start="url(#arr_bidir_start)" marker-end="url(#arr_bidir_end)"/>',
            ),
        ]
        for st_kind, lbl, glyph in style_defs:
            if st_kind not in self.used_styles:
                continue
            lw = text_width(lbl, lbl_size, "sans600")
            svg = glyph + svg_text(31.0, 0.36 * lbl_size, lbl, lbl_size, lbl_color, FONT_SANS, 600, "start")
            items1.append((svg, 31.0 + lw + gap_sig))
        if self.panels_map:
            glyph = (
                f'<line x1="1.5" y1="4.6" x2="12.5" y2="-4.6" stroke="{ZOOM_RED}" stroke-width="1.5" stroke-dasharray="4,2.6" stroke-linecap="round"/>'
                f'<line x1="11.5" y1="4.6" x2="22.5" y2="-4.6" stroke="{ZOOM_RED}" stroke-width="1.5" stroke-dasharray="4,2.6" stroke-linecap="round"/>'
            )
            lw = text_width("Zoom", lbl_size, "sans600")
            svg = glyph + svg_text(27.0, 0.36 * lbl_size, "Zoom", lbl_size, lbl_color, FONT_SANS, 600, "start")
            items1.append((svg, 27.0 + lw + gap_sig))

        items2: list[tuple[str, float]] = []
        if self.mapping["hidden_globals"]:
            items2.append(caption("Hidden Globals (Loads)"))
            kind_color = {"clock": "#B9791F", "reset": "#B0513C"}
            for g in self.mapping["hidden_globals"]:
                token = f"{clean_en(g['scope'], 'scope')}.{clean_en(g['net'], 'net')} ({g['fanout']})"
                chip_size = 9.6
                tw = text_width(token, chip_size, "sans600")
                cw = tw + 27.0
                dot = kind_color.get(str(g.get("kind", "")), "#7C8FA3")
                chip = (
                    f'<rect x="0" y="-8.6" width="{num(cw)}" height="17.2" rx="8.6" fill="#F1F4F8" '
                    'stroke="#D2DCE5" stroke-width="0.9"/>'
                    f'<circle cx="9.8" cy="0" r="2.8" fill="{dot}"/>'
                    + svg_text(16.4, 0.36 * chip_size, token, chip_size, "#2F455A", FONT_SANS, 600, "start")
                )
                items2.append((chip, cw + gap_chip))

        row1_w = sum(w for _, w in items1) - gap_cls
        row2_w = (sum(w for _, w in items2) - gap_chip) if items2 else 0.0
        pad = 20.0
        bar_w = max(row1_w, row2_w) + 2 * pad
        has_row2 = bool(items2)
        bar_h = 63.0 if has_row2 else 35.0
        avail = max(120.0, total_w - 14.0)
        factor = min(1.16, avail / bar_w)
        bx = (total_w - bar_w) / 2.0
        out = [
            f'<g id="legend" transform="translate({num(total_w / 2)},{num(y_top)}) scale({factor:.4f}) '
            f'translate({num(-total_w / 2)},{num(-y_top)})">'
        ]
        out.append(
            f'<rect x="{num(bx + 1.5)}" y="{num(y_top + 3.2)}" width="{num(bar_w)}" height="{num(bar_h)}" rx="11" '
            'fill="#152539" fill-opacity="0.07"/>'
        )
        out.append(
            f'<rect x="{num(bx)}" y="{num(y_top)}" width="{num(bar_w)}" height="{num(bar_h)}" rx="11" '
            'fill="#FFFFFF" stroke="#C7D2DD" stroke-width="1.15"/>'
        )
        y1 = y_top + (18.5 if has_row2 else 17.5)
        x0 = bx + pad + max(0.0, (bar_w - 2 * pad - row1_w) / 2.0)
        for svg, w in items1:
            out.append(f'<g transform="translate({num(x0)},{num(y1)})">{svg}</g>')
            x0 += w
        if has_row2:
            out.append(
                f'<line x1="{num(bx + pad)}" y1="{num(y_top + 32.5)}" x2="{num(bx + bar_w - pad)}" '
                f'y2="{num(y_top + 32.5)}" stroke="#E7ECF1" stroke-width="1"/>'
            )
            y2 = y_top + 46.0
            x0 = bx + pad + max(0.0, (bar_w - 2 * pad - row2_w) / 2.0)
            for svg, w in items2:
                out.append(f'<g transform="translate({num(x0)},{num(y2)})">{svg}</g>')
                x0 += w
        out.append("</g>")
        return "".join(out), bar_h * factor

    # ---- 整图装配 ---------------------------------------------------------

    def build_svg(self) -> str:
        """装配主面板、展开面板、放大视锥与底栏图例，输出完整 SVG 文本。"""
        main_panel = self.layout_panel(self.top, is_expand=False)
        expand_panels: list[tuple[list[str], PanelLayout]] = []
        for module, inst_names in self.panels_map.items():
            ep = self.layout_panel(module, is_expand=True)
            expand_panels.append((inst_names, ep))

        max_h = max([main_panel.panel_h] + [ep.panel_h for _, ep in expand_panels])
        margin_x = 30.0
        margin_y = 48.0

        main_panel.panel_x = margin_x
        main_panel.panel_y = margin_y + (max_h - main_panel.panel_h) / 2.0

        cur_x = main_panel.panel_x + main_panel.panel_w
        for _, ep in expand_panels:
            # 面板间留出净空：容纳双红虚线视锥与展开面板左侧的边界焊盘/引脚标签
            gap_between = 104.0
            ep.panel_x = cur_x + gap_between
            ep.panel_y = margin_y + (max_h - ep.panel_h) / 2.0
            cur_x = ep.panel_x + ep.panel_w

        content_w = cur_x + margin_x
        legend_y = margin_y + max_h + 30.0
        legend_svg, legend_h = self.render_legend(content_w, legend_y)
        total_h = legend_y + legend_h + 24.0

        # HybridDNN 风格双红虚线视锥：起点落在高亮卡片圆角弧上，终点落在展开面板圆角弧上
        corner = 0.2929  # 1 - sqrt(2)/2：45 度弧点到包围盒角点的距离系数
        cones: list[str] = []
        cone_lines: list[str] = []
        for inst_names, ep in expand_panels:
            for name in inst_names:
                if name not in main_panel.boxes:
                    continue
                b = main_panel.boxes[name]
                bx1 = main_panel.panel_x + 10 * b.right
                by0 = main_panel.panel_y + 10 * b.y
                by1 = main_panel.panel_y + 10 * b.bottom
                st_top = (bx1 - corner * CARD_RX, by0 + corner * CARD_RX)
                st_bot = (bx1 - corner * CARD_RX, by1 - corner * CARD_RX)
                en_top = (ep.panel_x + corner * PANEL_RX, ep.panel_y + corner * PANEL_RX)
                en_bot = (ep.panel_x + corner * PANEL_RX, ep.panel_y + ep.panel_h - corner * PANEL_RX)
                poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in (st_top, en_top, en_bot, st_bot))
                cones.append(f'<polygon points="{poly}" fill="url(#cone_grad)" stroke="none"/>')
                dash = f'stroke-dasharray="6.5,4.2"'
                cone_lines.append(
                    f'<line x1="{st_top[0]:.1f}" y1="{st_top[1]:.1f}" x2="{en_top[0]:.1f}" y2="{en_top[1]:.1f}" '
                    f'stroke="{ZOOM_RED}" stroke-width="1.55" {dash} stroke-linecap="round"/>'
                    f'<line x1="{st_bot[0]:.1f}" y1="{st_bot[1]:.1f}" x2="{en_bot[0]:.1f}" y2="{en_bot[1]:.1f}" '
                    f'stroke="{ZOOM_RED}" stroke-width="1.55" {dash} stroke-linecap="round"/>'
                )
                for ax_, ay_ in (st_top, st_bot):
                    cone_lines.append(
                        f'<circle cx="{ax_:.1f}" cy="{ay_:.1f}" r="3.1" fill="{ZOOM_RED}" stroke="#FFFFFF" stroke-width="1.3"/>'
                    )
                for ax_, ay_ in (en_top, en_bot):
                    cone_lines.append(
                        f'<circle cx="{ax_:.1f}" cy="{ay_:.1f}" r="2.8" fill="#FFFFFF" stroke="{ZOOM_RED}" stroke-width="1.5"/>'
                    )
        zoom_svg = ""
        if cones or cone_lines:
            zoom_svg = '<g id="zoom_cones">' + "".join(cones) + "".join(cone_lines) + "</g>"

        body_parts: list[str] = []
        body_parts.extend(self.render_panel(main_panel))
        if zoom_svg:
            body_parts.append(zoom_svg)
        for _, ep in expand_panels:
            body_parts.extend(self.render_panel(ep))

        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{math.ceil(content_w)}" height="{math.ceil(total_h)}" '
            f'viewBox="0 0 {content_w:.1f} {total_h:.1f}">\n'
            f'<rect width="{content_w:.1f}" height="{total_h:.1f}" fill="{PAPER}"/>\n'
            + self.draw_defs()
            + "\n"
            + "\n".join(body_parts)
            + "\n"
            + legend_svg
            + "\n</svg>\n"
        )


# ---------------------------------------------------------------------------
# 七、命令行入口（与主仓库 render_diagram.py 完全兼容）
# ---------------------------------------------------------------------------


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
