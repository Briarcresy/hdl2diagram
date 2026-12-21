"""可选的 SVG 硬件图元。坐标均为 viewBox 单位。"""

from dataclasses import dataclass
from xml.etree import ElementTree as ET

INK = "#193752"
BLUE = "#316a99"
TEAL = "#207862"
AMBER = "#a55718"


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float

    def port(self, side, fraction=0.5):
        if not 0 <= fraction <= 1:
            raise ValueError("端口位置应在 0 到 1 之间")
        u, v = {
            "left": (0, fraction),
            "right": (1, fraction),
            "top": (fraction, 0),
            "bottom": (fraction, 1),
        }[side]
        return self.x + self.w * u, self.y + self.h * v


def add(parent, tag, **attrs):
    return ET.SubElement(
        parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()}
    )


class Drawing:
    def __init__(self, width, height):
        self.root = ET.Element(
            "svg",
            xmlns="http://www.w3.org/2000/svg",
            viewBox=f"0 0 {width} {height}",
            width=str(width),
            height=str(height),
        )
        add(self.root, "rect", width=width, height=height, fill="white")
        defs = add(self.root, "defs")
        for name, color in [("data", INK), ("control", AMBER)]:
            m = add(
                defs,
                "marker",
                id=name,
                markerWidth=10,
                markerHeight=10,
                markerUnits="userSpaceOnUse",
                refX=10,
                refY=5,
                orient="auto-start-reverse",
            )
            add(m, "path", d="M0 0L10 5L0 10Z", fill=color)

    def text(self, x, y, label, size=16):
        add(
            self.root,
            "text",
            x=x,
            y=y + size * 0.34,
            font_family="DejaVu Sans, sans-serif",
            font_size=size,
            font_weight=600,
            text_anchor="middle",
            fill=INK,
        ).text = str(label)

    def module(self, x, y, label, w=164, h=72, role="compute"):
        fill, stroke = {
            "compute": ("#eaf4ff", BLUE),
            "memory": ("#e4f5ed", TEAL),
            "control": ("#fff1dc", AMBER),
        }[role]
        add(
            self.root,
            "rect",
            x=x,
            y=y,
            width=w,
            height=h,
            rx=7,
            fill=fill,
            stroke=stroke,
            stroke_width=1.6,
        )
        if label:
            self.text(x + w / 2, y + h / 2, label)
        return Box(x, y, w, h)

    def grid(self, x, y, label, cols, rows, w=164, h=96, role="memory"):
        if min(cols, rows) < 1 or (w - 32) / cols < 6 or (h - 46) / rows < 5:
            raise ValueError("格子过密，请扩大图元或折叠阵列")
        box = self.module(x, y, "", w, h, role)
        self.text(x + w / 2, y + 21, label)
        dx, dy = (w - 32) / cols, (h - 46) / rows
        for i in range(cols):
            for j in range(rows):
                add(
                    self.root,
                    "rect",
                    x=x + 17 + i * dx,
                    y=y + 36 + j * dy,
                    width=dx - 2,
                    height=dy - 2,
                    rx=1,
                    fill="white",
                    stroke=TEAL if role == "memory" else BLUE,
                )
        return box

    def fifo(self, x, y, label, slots):
        return self.grid(x, y, label, slots, 1, h=70)

    def sram(self, x, y, label, banks):
        return self.grid(x, y, label, banks, 4)

    def pe_array(self, x, y, cols, rows, label="PE Array"):
        return self.grid(x, y, label, cols, rows, role="compute")

    def mux(self, x, y):
        add(
            self.root,
            "polygon",
            points=f"{x},{y} {x + 60},{y + 14} {x + 60},{y + 74} {x},{y + 88}",
            fill="#eaf4ff",
            stroke=BLUE,
            stroke_width=2,
        )
        self.text(x + 30, y + 44, "MUX", 14)
        return Box(x, y, 60, 88)

    def operator(self, x, y, symbol):
        add(
            self.root,
            "circle",
            cx=x + 24,
            cy=y + 24,
            r=24,
            stroke=BLUE,
            stroke_width=2,
            fill="white",
        )
        self.text(x + 24, y + 24, symbol, 22)
        return Box(x, y, 48, 48)

    def arrow(self, source, target, via=(), control=False, bus=False, both=False):
        points = [source, *via, target]
        if any(a == b for a, b in zip(points, points[1:])):
            raise ValueError("删除重复拐点")
        marker = "url(#control)" if control else "url(#data)"
        wire = add(
            self.root,
            "polyline",
            points=" ".join(f"{x},{y}" for x, y in points),
            fill="none",
            stroke=AMBER if control else INK,
            stroke_width=4 if bus else 2,
            stroke_linejoin="round",
            marker_end=marker,
        )
        if control:
            wire.set("stroke-dasharray", "6 4")
        if both:
            wire.set("marker-start", marker)
        return wire

    def save(self, path):
        ET.indent(self.root)
        ET.ElementTree(self.root).write(path, encoding="utf-8")
