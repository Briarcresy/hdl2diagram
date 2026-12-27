#!/usr/bin/env python3
"""按名称从 assets/symbols/ 提取硬件符号的 SVG 片段。

示例：
  python3 scripts/cli.py svg symbols --list
  python3 scripts/cli.py svg symbols mux --inputs 2 --x 120 --y 80 --scale 1.5 --color "#2f5d8a" --id mux_sel
  python3 scripts/cli.py svg symbols fifo --info      # 附带该符号的尺寸与端口坐标说明
"""

from dataclasses import dataclass
from functools import lru_cache
import argparse
import math
import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr
from pathlib import Path
import re
import sys

LIBRARY = Path(__file__).resolve().parents[3] / "assets" / "symbols"
RELATIONS = {"eq": "=", "ne": "≠", "lt": "<", "le": "≤", "gt": ">", "ge": "≥"}
ALIASES = {
    "cmp": "comparator",
    "dff": "register",
    "d-ff": "register",
    "reg": "register",
    "flop": "register",
    "multiplexer": "mux",
    "mux 2": "mux",
    "mux 2:1": "mux",
    "mux n": "mux",
    "mux n:1": "mux",
    "demux 1:n": "demux",
    "demultiplexer": "demux",
    "一分多": "demux",
    "shift": "left shift",
    "shifter": "left shift",
    "移位器": "left shift",
    "lshift": "left shift",
    "rshift": "right shift",
    "add": "adder",
    "fifo": "sync fifo",
    "xbar": "crossbar",
    "buffer": "buf",
}


def find(items, query):
    q = query.strip().lower()
    q = ALIASES.get(q, q)
    if q == "register":
        q = "register / d-ff"
    exact = [i for i in items if i[1].lower() == q]
    if exact:
        return exact[0]
    hits = [i for i in items if q in i[0].lower()]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise KeyError(f"未找到符号：{query}。用 --list 查看全部。")
    raise KeyError("匹配到多个符号：" + "；".join(h[1] for h in hits))


def _assets(path):
    files = path.glob("*.svg") if path.is_dir() else [path]
    for file in files:
        root = ET.parse(file).getroot()
        for el in root.iter():
            el.tag = el.tag.removeprefix("{http://www.w3.org/2000/svg}")
        for group in root.findall("defs/g"):
            yield root.attrib["data-section"], group


def _ports(group):
    fields = []
    for attr, title in (("inputs", "输入"), ("outputs", "输出"), ("control", "控制")):
        points = group.get("data-" + attr)
        if points:
            fields.append(title + " " + "、".join(f"({p})" for p in points.split(";")))
    return "，".join(fields)


@lru_cache(maxsize=16)
def _catalog(path):
    """一次读取全部分类和变体，后续只按名称和变体查表。"""
    if path.suffix.lower() == ".md" and not path.is_dir():
        raise ValueError("请使用 SVG 符号文件或分类目录")
    entries = {}
    for section, group in sorted(
        _assets(path), key=lambda pair: int(pair[0].split(".")[0])
    ):
        name = group.attrib["data-name"]
        title = name + " · " + group.attrib["data-name-zh"]
        width, height = (group.attrib["data-" + k] for k in ("width", "height"))
        svg = ET.tostring(group[0], encoding="unicode").strip()
        item = (title, name, section, svg, f"{width} × {height}", _ports(group))
        anchors = {
            key: tuple(
                tuple(map(float, xy.split(",")))
                for xy in group.get("data-" + key, "").split(";")
                if xy
            )
            for key in ("inputs", "outputs", "control")
        }
        entries[name, group.get("data-variant")] = (
            item,
            float(width),
            float(height),
            anchors,
        )
    if not entries:
        raise ValueError(f"未找到图元：{path}")
    return entries


def load(path=LIBRARY, variant=None):
    return [
        entry[0]
        for (name, kind), entry in _catalog(path).items()
        if kind == (variant if name == "Comparator" else None)
    ]


def render(svg, x, y, scale, color, ident):
    tf = f"translate({x:g} {y:g})" + (f" scale({scale:g})" if scale != 1 else "")
    attrs = [f"id={quoteattr(ident)}"] if ident else []
    attrs.append(f'transform="{tf}"')
    if color:
        attrs.append(f"color={quoteattr(color)}")
    return f"<g {' '.join(attrs)}>\n{svg}\n</g>"


@dataclass(frozen=True)
class Symbol:
    svg: str
    width: float
    height: float
    anchors: dict
    info: str


def symbol(
    query,
    *,
    x=0,
    y=0,
    scale=1,
    color=None,
    ident=None,
    compare=None,
    inputs=None,
    outputs=None,
    library=LIBRARY,
):
    """按画布坐标返回图元、缩放后的尺寸及端口。"""
    if compare is not None and compare not in (*RELATIONS, "multi", "selectable"):
        raise ValueError("不支持的比较器类型")
    if any(type(n) is not int for n in (inputs, outputs) if n is not None):
        raise ValueError("端口数须为整数")
    if not all(map(math.isfinite, (x, y, scale))):
        raise ValueError("坐标和缩放比例必须为有限数")
    if ident is not None and not re.fullmatch(r"[A-Za-z_][\w.:-]*", ident):
        raise ValueError("请使用以字母或下划线开头的 SVG ID")
    if color and not re.fullmatch(
        r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?|[a-zA-Z]+|rgba?\([0-9.,% ]+\)", color
    ):
        raise ValueError("请使用颜色名、十六进制或 RGB 颜色")
    if scale <= 0:
        raise ValueError("缩放比例必须为正")
    title, name, sec, svg, intro, note = find(load(library, compare), query)
    if compare and name != "Comparator":
        raise ValueError("--compare 仅用于比较器")
    _, width, height, ports = _catalog(library)[name, compare]
    anchors = ports.copy()
    if inputs is not None and (name != "MUX" or inputs < 2):
        raise ValueError("--inputs 仅用于 MUX，输入数至少为 2")
    if outputs is not None and (name != "DEMUX" or outputs < 2):
        raise ValueError("--outputs 仅用于 DEMUX，输出数至少为 2")
    if name in ("MUX", "DEMUX"):
        mux = name == "MUX"
        four_way = query.strip().lower() in ("mux n", "mux n:1", "demux 1:n")
        n = (inputs if mux else outputs) or (4 if four_way else 2)
        if n != 2:
            template = "M0 {:g} H17" if mux else "M47 {:g} H64"
            baseline = template.format(20) + " " + template.format(60)
            # 端口多时把首尾引线收进长边，避免落在梯形顶点之外。
            margin = 2 if n >= 20 else 0
            step = (80 - 2 * margin) / n
            ys = [f"{margin + step * (i + 0.5):g}" for i in range(n)]
            anchors["inputs" if mux else "outputs"] = [
                (0 if mux else 64, float(y)) for y in ys
            ]
            leads = " ".join(template.format(float(y)) for y in ys)
            side = "输入" if mux else "输出"
            note = re.sub(side + r" [^，]+", side + "端纵坐标 " + "、".join(ys), note)
            if baseline not in svg:
                raise ValueError("当前符号库缺少可调整的多路端口")
            svg = svg.replace(baseline, leads)
        field = "inputs" if mux else "outputs"
        svg = svg.replace(
            "<polygon ",
            f'<polygon data-symbol="{name.lower()}" data-{field}="{n}" ',
            1,
        )
        note += " 梯形内留白，文字和箭头放在外部。"
        note += f" 本次生成 {n} 路{'输入' if mux else '输出'}。"
    fragment = render(svg, x, y, scale, color, ident)
    fragment = fragment.replace(
        "<g ", f'<g data-source="library" data-library-symbol={quoteattr(name)} ', 1
    )
    ET.fromstring(fragment)
    points = {
        key: tuple((x + px * scale, y + py * scale) for px, py in coords)
        for key, coords in anchors.items()
    }
    return Symbol(
        fragment,
        width * scale,
        height * scale,
        points,
        f"{title}（{sec}）\n{intro}\n{note}",
    )


def main(argv=None, *, prog=None):
    ap = argparse.ArgumentParser(
        prog=prog,
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("name", nargs="?", help="符号名，如 adder、mux、sync fifo")
    ap.add_argument(
        "--compare",
        choices=[*RELATIONS, "multi", "selectable"],
        help="比较器的固定条件、三路结果或运行时选择",
    )
    ap.add_argument("--inputs", type=int, help="MUX 输入数，默认 2，至少 2")
    ap.add_argument("--outputs", type=int, help="DEMUX 输出数，默认 2，至少 2")
    ap.add_argument("--list", action="store_true", help="列出全部符号")
    ap.add_argument("--info", action="store_true", help="同时输出尺寸与端口坐标说明")
    ap.add_argument("--x", type=float, default=0)
    ap.add_argument("--y", type=float, default=0)
    ap.add_argument("--scale", type=float, default=1)
    ap.add_argument("--color", help="线条与文字颜色（设置外层 color）")
    ap.add_argument("--id", dest="ident", help="外层 <g> 的 id，须全图唯一")
    ap.add_argument("--library", type=Path, default=LIBRARY, help="分类 SVG 文件或目录")
    args = ap.parse_args(argv)
    try:
        if args.list:
            for title, _, sec, *_ in load(args.library):
                print(f"{title}\t[{sec}]")
            return 0
        if not args.name:
            ap.error("需要符号名或 --list")
        result = symbol(
            args.name,
            x=args.x,
            y=args.y,
            scale=args.scale,
            color=args.color,
            ident=args.ident,
            compare=args.compare,
            inputs=args.inputs,
            outputs=args.outputs,
            library=args.library,
        )
    except (KeyError, OSError, ValueError, IndexError, ET.ParseError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    if args.info:
        print("<!-- " + result.info.replace("--", "- -") + "\n-->")
    print(result.svg)
    return 0
