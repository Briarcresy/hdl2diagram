"""检查 SVG 文档与可见文字，按需调用 Inkscape 估算几何问题。"""

import argparse
import itertools
import json
import math
from pathlib import Path
import re

if __package__:
    from .hdl2diagram import platform_tools as tools
else:
    from hdl2diagram import platform_tools as tools
import subprocess
import tempfile
import xml.etree.ElementTree as ET

CJK = re.compile(
    r"[\u3001-\u30ff\u3400-\u9fff\uac00-\ud7af\uf900-\ufaff\U00020000-\U000323af]"
)
INSTANCE = re.compile(r"\b(?:u_\w+|\w+_inst|[a-z][a-z0-9]*(?:_[a-z0-9]+){3,})\b", re.I)


def local(name):
    return name.split("}")[-1].lower()


def viewbox(root):
    parts = re.split(r"\s*,\s*|\s+", root.get("viewBox", "").strip())
    if len(parts) != 4 or any("_" in v for v in parts):
        raise ValueError("缺少或无效的 viewBox")
    x, y, w, h = map(float, parts)
    if not all(map(math.isfinite, (x, y, w, h))) or min(w, h) <= 0:
        raise ValueError("无效的 viewBox")
    return x, y, w, h


def unsafe(value):
    value = re.sub(r"/\*.*?\*/", "", value.lower(), flags=re.S)
    return (
        "javascript:" in re.sub(r"\s", "", value)
        or "@import" in value
        or any(
            not ref.strip(" \t\r\n'\"").startswith("#")
            for ref in re.findall(r"url\s*\((.*?)\)", value, re.S)
        )
    )


def parse_font_size(value):
    if not value:
        return None
    match = re.match(r"^\s*([\d.]+)\s*(px|pt)?\s*$", value, re.I)
    if not match:
        return None
    size = float(match.group(1))
    unit = (match.group(2) or "px").lower()
    return size * (4.0 / 3.0 if unit == "pt" else 1.0)


def check_font_scale(root, box, warnings, design=False):
    _, _, w, h = box
    # 极端竖长图不盲目用过宽阈值，常规图直接以 viewBox 宽度作为阅读缩放基准。
    if w <= 0 or (not design and h > w * 1.8):
        return
    tag_fs, cls_fs, id_fs = {}, {}, {}
    for el in root.iter():
        if local(el.tag) != "style":
            continue
        css = re.sub(r"/\*.*?\*/", "", "".join(el.itertext()), flags=re.S)
        for sel, body in re.findall(r"([^{}]+)\{([^{}]+)\}", css):
            fm = re.search(r"font-size\s*:\s*([^;]+)", body, re.I)
            size = parse_font_size(fm.group(1)) if fm else None
            if size is None:
                continue
            for item in sel.split(","):
                item = item.strip()
                if item.startswith("#"):
                    id_fs[item[1:]] = size
                elif "." in item:
                    tag_part, cls_part = item.split(".", 1)
                    if not tag_part or tag_part.lower() in (
                        "text",
                        "tspan",
                        "g",
                        "svg",
                    ):
                        cls_fs[cls_part.strip()] = size
                elif item.lower() in ("text", "tspan", "g", "svg"):
                    tag_fs[item.lower()] = size
    sizes = []

    def walk(el, cur_fs, cur_scale):
        tag = local(el.tag)
        if tag in ("defs", "style", "title", "desc"):
            return
        fs = tag_fs.get(tag, cur_fs)
        for cls in el.get("class", "").split():
            if cls in cls_fs:
                fs = cls_fs[cls]
        key = el.get("id")
        if key in id_fs:
            fs = id_fs[key]
        st = el.get("style", "")
        sm = re.search(r"font-size\s*:\s*([^;]+)", st, re.I)
        if sm:
            parsed = parse_font_size(sm.group(1))
            if parsed is not None:
                fs = parsed
        attr_fs = parse_font_size(el.get("font-size"))
        if attr_fs is not None:
            fs = attr_fs
        scale = cur_scale
        tm = re.search(
            r"scale\(\s*([\d.]+)(?:\s*[,\s]\s*([\d.]+))?\s*\)", el.get("transform", "")
        )
        if tm:
            sx = float(tm.group(1))
            sy = float(tm.group(2) or sx)
            scale *= (sx + sy) / 2.0
        if tag == "text":
            if "".join(el.itertext()).strip() and fs is not None:
                sizes.append(fs * scale)
            return
        for child in el:
            walk(child, fs, scale)

    walk(root, None, 1.0)
    if design:
        if sizes and min(sizes) < 11:
            warnings.append(
                f"工程图原尺寸下最小字号仅 {min(sizes):.1f}，请检查端口和网名"
            )
        return
    if len(sizes) < 5:
        return
    sizes.sort()
    median = sizes[len(sizes) // 2]
    ratio = median / w
    if ratio < 0.0085:
        equiv = ratio * 1000.0
        warnings.append(
            f"整体字号相对画布偏小: 中位字号 {median:.1f} / 画布宽 {w:.0f} = {ratio * 100:.2f}%"
            f"（缩至 1000px 宽约 {equiv:.1f}px）。建议精简灰色小字并按内容密度放大模块名"
            f"（常规/双栏约 1.2%–1.8% W，高密度三栏尽量 ≥0.95% W）"
        )


SVG_NS = "http://www.w3.org/2000/svg"
WHITE = {"white", "#fff", "#ffffff", "rgb(255,255,255)"}
BANNED_TAGS = {"filter": "<filter>", "foreignobject": "<foreignObject>"}


def num(value, default=None):
    match = re.match(r"^\s*(-?[\d.]+)\s*(px)?\s*$", value or "")
    return float(match.group(1)) if match else default


BG_PROPERTIES = {
    "fill",
    "fill-opacity",
    "opacity",
    "display",
    "visibility",
    "transform",
    "clip-path",
    "mask",
    "x",
    "y",
    "width",
    "height",
    "rx",
    "ry",
}


def declarations(body):
    for decl in re.sub(r"/\*.*?\*/", "", body, flags=re.S).split(";"):
        name, sep, value = decl.partition(":")
        name = name.strip().lower()
        if not sep or name not in BG_PROPERTIES:
            continue
        value, important = re.subn(r"!\s*important\s*$", "", value.lower())
        if value.strip():
            yield name, value.strip(), important


def background_selector(selector):
    """解析复合选择器、后代和直接子元素，按 ID、类、标签分别计权。"""
    selector = re.sub(r"\s*>\s*", ">", selector.strip())
    tokens = re.split(r"(>|\s+)", selector)
    if not all(tokens) or len(tokens) % 2 != 1:
        raise ValueError("无法确认纯白背景，选择器无效：" + selector)
    ids = classes = tags = 0
    for i in range(0, len(tokens), 2):
        part = tokens[i]
        if not re.fullmatch(r"(?:\*|[\w-]+)?(?:[.#][\w-]+|:root)*", part):
            raise ValueError("无法确认纯白背景，暂不支持选择器：" + selector)
        tokens[i] = re.findall(r"[.#][\w-]+|:root|[\w-]+", part)
        ids += part.count("#")
        classes += part.count(".") + part.count(":")
        tags += int(part[0] not in "*.#:")
    return (ids, classes, tags), tokens


def matches_background(tokens, path):
    # 从根向下保留所有可能的匹配位置，避免重复祖先导致误判。
    positions = set()
    for i in range(0, len(tokens), 2):
        start = 0 if not i else min(positions) + 1
        direct = i and tokens[i - 1] == ">"
        positions = {
            j
            for j in range(start, len(path))
            if (not direct or j - 1 in positions)
            and all(key in path[j] for key in tokens[i])
        }
        if not positions:
            return False
    return len(path) - 1 in positions


def opaque(value):
    value = value.strip()
    return float(value[:-1]) == 100 if value.endswith("%") else float(value) == 1


def background(root):
    """按重要性、内联样式、选择器优先级和源码顺序解析白底样式。"""
    rules = []
    for node in root.iter():
        if local(node.tag) != "style":
            continue
        css = re.sub(r"/\*.*?\*/", "", "".join(node.itertext()), flags=re.S)
        if re.search(r"[^{}]*\{[^{}]*\{", css):
            raise ValueError("无法确认纯白背景，暂不支持嵌套 CSS 规则")
        for selectors, body in re.findall(r"([^{}]+)\{([^{}]+)\}", css):
            values = list(declarations(body))
            if values:
                for selector in selectors.split(","):
                    rules.append((*background_selector(selector), values))
    rules.sort(key=lambda rule: rule[0])

    def visit(el, inherited, path=()):
        tag = local(el.tag)
        if tag in {
            "defs",
            "style",
            "title",
            "desc",
            "metadata",
            "marker",
            "lineargradient",
            "radialgradient",
            "symbol",
            "clippath",
            "mask",
            "pattern",
        }:
            return None
        keys = {tag, "#" + el.get("id", "")}
        keys.update("." + c for c in el.get("class", "").split())
        if el is root:
            keys.add(":root")
        path = (*path, keys)
        props = {**inherited, **el.attrib}
        important = {}
        styles = [
            values for _, tokens, values in rules if matches_background(tokens, path)
        ]
        styles.append(declarations(el.get("style", "")))
        for values in styles:
            for name, value, priority in values:
                target = important if priority else props
                target[name] = value
        props.update(important)
        if (
            props.get("display") == "none"
            or tag not in ("svg", "g")
            and props.get("visibility")
            in (
                "hidden",
                "collapse",
            )
        ):
            return None
        if any(
            props.get(k, "none") != "none" for k in ("transform", "clip-path", "mask")
        ) or not opaque(props.get("opacity", "1")):
            raise ValueError(
                "无法确认纯白背景，请将不透明白底矩形置于根节点下，避免变换或裁剪"
            )
        if tag in ("g", "svg"):
            for child in el:
                result = visit(
                    child,
                    {
                        k: props[k]
                        for k in ("fill", "fill-opacity", "visibility")
                        if k in props
                    },
                    path,
                )
                if result is not None:
                    return result
            return None
        if (
            tag == "rect"
            and all(num(props.get(k, "0")) == 0 for k in ("rx", "ry"))
            and opaque(props.get("fill-opacity", "1"))
            and re.sub(r"\s", "", props.get("fill", "").lower()) in WHITE
        ):
            return props
        return {}

    return visit(root, {})


def check_hard_rules(root, box, errors, warnings):
    """核对 SKILL.md 中的跨渲染器硬性要求。"""
    x, y, w, h = box
    if not root.tag.startswith("{" + SVG_NS + "}"):
        errors.append(f'根元素缺少 xmlns="{SVG_NS}"')
    ids = {el.get("id") for el in root.iter() if el.get("id")}
    for el in root.iter():
        tag = local(el.tag)
        if not el.tag.startswith("{" + SVG_NS + "}") or tag in {
            "html",
            "div",
            "body",
            "span",
            "iframe",
        }:
            errors.append(f"非 SVG 元素：{el.tag}")
        if tag == "style" and re.search(
            r"\bfilter\s*:",
            re.sub(r"/\*.*?\*/", "", "".join(el.itertext()), flags=re.S),
            re.I,
        ):
            errors.append("禁用样式表中的 filter")
        if tag in BANNED_TAGS:
            errors.append(f"禁用元素 {BANNED_TAGS[tag]}")
        if "filter" in el.attrib or re.search(r"filter\s*:", el.get("style", ""), re.I):
            errors.append("禁用 filter 属性/样式")
        refs = re.findall(r"url\(\s*['\"]?#([^)'\"\s]+)", " ".join(el.attrib.values()))
        if tag == "style":
            refs += re.findall(r"url\(\s*['\"]?#([^)'\"\s]+)", "".join(el.itertext()))
        for attr, value in el.attrib.items():
            if local(attr) == "href" and value.startswith("#"):
                refs.append(value[1:])
        for ref in refs:
            if ref not in ids:
                errors.append(f"引用了不存在的 id: #{ref}")
    width, height = num(root.get("width")), num(root.get("height"))
    if width and height and abs(width / height - w / h) > 0.02 * (w / h):
        errors.append(
            f"width/height ({width:g}×{height:g}) 与 viewBox ({w:g}×{h:g}) 比例不一致"
        )
    elif (root.get("width") or root.get("height")) and not (width and height):
        if not str(root.get("width", "")).endswith("%"):
            warnings.append(
                "width/height 缺失或使用了非像素单位，建议与 viewBox 同比例"
            )
    bg = background(root)
    ok = False
    if bg:
        bx, by = num(bg.get("x", "0")), num(bg.get("y", "0"))
        bw, bh = bg.get("width", ""), bg.get("height", "")
        bw = w if bw.strip() == "100%" else num(bw)
        bh = h if bh.strip() == "100%" else num(bh)
        ok = (
            bx is not None
            and by is not None
            and bw is not None
            and bh is not None
            and bx <= x
            and by <= y
            and bx + bw >= x + w
            and by + bh >= y + h
        )
    if not ok:
        errors.append("首个可见图元必须是铺满 viewBox 的纯白背景 <rect>")


NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"


def route_points(el):
    """将线性路径拆成子路径。遇到曲线或无法识别的命令时整条跳过。"""
    tag = local(el.tag)
    if tag == "line":
        coords = [num(el.get(k, "0")) for k in ("x1", "y1", "x2", "y2")]
        if None in coords:
            return []
        return [[tuple(coords[:2]), tuple(coords[2:])]]
    raw = el.get("points" if tag in ("polyline", "polygon") else "d", "")
    token = NUMBER + r"|[MmLlHhVvZz]"
    if re.sub(token + r"|[\s,]", "", raw):
        return []
    tokens = re.findall(token, raw)
    if tag in ("polyline", "polygon"):
        tokens.insert(0, "M")
    paths = []
    i = 0
    x = y = 0
    cmd = ""
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
        op = cmd.upper()
        if not cmd or (not paths and op != "M"):
            return []
        if op == "Z":
            x, y = paths[-1][0]
            paths[-1].append((x, y))
            cmd = ""
            continue
        n = 1 if op in ("H", "V") else 2
        values = tokens[i : i + n]
        if len(values) != n or any(v.isalpha() for v in values):
            return []
        i += n
        if op != "V":
            x = float(values[0]) + (x if cmd.islower() else 0)
        if op != "H":
            y = float(values[-1]) + (y if cmd.islower() else 0)
        if op == "M":
            paths.append([])
            cmd = "l" if cmd == "m" else "L"
        paths[-1].append((x, y))
    return paths


def canvas_paths(root, box):
    """把嵌套平移及缩放换算到 Inkscape 查询所用的画布坐标。"""

    def visit(el, sx, sy, tx, ty):
        tag = local(el.tag)
        if tag in {"defs", "marker", "symbol", "clippath", "pattern", "mask"} or (
            tag == "svg" and el is not root
        ):
            return
        if (
            el.get("display") == "none"
            or el.get("visibility") == "hidden"
            or re.search(r"(?:transform\s*:|display\s*:\s*none)", el.get("style", ""))
        ):
            return
        transform = el.get("transform", "").strip()
        while transform:
            match = re.match(
                r"(translate|scale|matrix)\s*\(([^()]*)\)[,\s]*", transform
            )
            if not match:
                return
            transform = transform[match.end() :]
            op, body = match.groups()
            if re.sub(NUMBER + r"|[\s,]", "", body):
                return
            v = list(map(float, re.findall(NUMBER, body)))
            if op == "matrix":
                if len(v) != 6 or v[1] or v[2]:
                    return
                tx += sx * v[4]
                ty += sy * v[5]
                sx *= v[0]
                sy *= v[3]
            elif len(v) in (1, 2):
                if op == "translate":
                    tx += sx * v[0]
                    ty += sy * (v[1] if len(v) == 2 else 0)
                else:
                    sx *= v[0]
                    sy *= v[-1]
            else:
                return
        if tag in ("line", "path", "polyline", "polygon"):
            yield (
                el,
                [
                    [(x * sx + tx, y * sy + ty) for x, y in path]
                    for path in route_points(el)
                ],
            )
        for child in el:
            yield from visit(child, sx, sy, tx, ty)

    yield from visit(root, 1, 1, -box[0], -box[1])


def route_segments(root, box):
    for el, paths in canvas_paths(root, box):
        if local(el.tag) == "polygon":
            continue
        segments = [(a, b) for path in paths for a, b in zip(path, path[1:]) if a != b]
        if segments:
            yield el, segments


def selector_shape(points):
    """识别左右两边竖直、上下斜边对称的梯形，返回长边所在侧及坐标。"""
    if len(points) != 4:
        return None
    (x, a), (u, b), (v, c), (y, d) = sorted(points)
    if x != u or v != y or x >= y or a >= b or c >= d:
        return None
    if abs(a + b - c - d) > 0.01 or abs(a - c) < 0.01:
        return None
    return ("mux", x, a, b) if a < c else ("demux", y, c, d)


def overlaps_selector(points, rect):
    """分离轴判定。文字包围盒仅接触边界或落在梯形外角时不算侵入。"""
    x, y, r, b = rect
    corners = [(x, y), (x, b), (r, y), (r, b)]
    axes = [(1, 0), (0, 1)]
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        axes.append((by - ay, ax - bx))
    for dx, dy in axes:
        p = [i * dx + j * dy for i, j in points]
        q = [i * dx + j * dy for i, j in corners]
        if min(max(p), max(q)) - max(min(p), min(q)) <= 0.01 * math.hypot(dx, dy):
            return False
    return True


def check_selectors(root, box, labels, descriptions, errors, warnings):
    """按画布坐标检查选择器。图元组外的文字和连线也参与检查。"""
    owners = {}
    for el in root.iter():
        if el.get("data-symbol", "").lower() in ("mux", "demux"):
            owners.update((child, el) for child in el.iter())
    found = set()
    bodies, leads, arrows = [], [], []
    for el, paths in canvas_paths(root, box):
        for pts in paths:
            if len(pts) < 2:
                continue
            closed = pts[0] == pts[-1] or local(el.tag) == "polygon"
            if closed:
                vertices = pts[:-1] if pts[0] == pts[-1] else pts
                shape = selector_shape(vertices)
                if shape:
                    bodies.append((el, vertices, shape))
                elif len(vertices) == 3:
                    arrows.append(tuple(sum(axis) / 3 for axis in zip(*vertices)))
                continue
            leads.extend((pts[0], pts[-1]))
            for side, point in (("start", pts[0]), ("end", pts[-1])):
                key = "marker-" + side
                if "url(" in el.get(key, "") or re.search(
                    key + r"\s*:\s*url\(", el.get("style", "")
                ):
                    arrows.append(point)
    for el, pts, (kind, x, top, bottom) in bodies:
        owner = owners.get(el)
        ident = el.get("id")
        report = errors
        if owner is None:
            if el.get("data-symbol"):
                continue
            warnings.append(f"{ident} 疑似 {kind.upper()}，请核实并标注 data-symbol")
            report = warnings
        else:
            found.add(owner)
            declared = owner.get("data-symbol").lower()
            if declared != kind:
                errors.append(
                    f"{ident} 声明为 {declared.upper()}，长边方向却对应 {kind.upper()}"
                )
            attr = "data-inputs" if declared == "mux" else "data-outputs"
            count = owner.get(attr, "")
            ports = {
                round(j, 5)
                for i, j in leads
                if abs(i - x) < 0.01 and top <= j <= bottom
            }
            if not re.fullmatch(r"[1-9][0-9]*", count) or count == "1":
                errors.append(f"{ident} 的 {attr} 必须是至少为 2 的整数")
            elif count != str(len(ports)):
                errors.append(
                    f"{ident} 声明 {count} 路，长边实际检测到 {len(ports)} 个端点"
                )
        for key, rect in labels.items():
            if overlaps_selector(pts, rect):
                report.append(
                    f"{ident} {kind.upper()} 内部须留白，发现文字 {descriptions[key]}"
                )
        for i, j in arrows:
            # 凸多边形内部点在所有有向边的同一侧，边界上的端口箭头合法。
            cross = [
                (b - a) * (j - c) - (d - c) * (i - a)
                for (a, c), (b, d) in zip(pts, pts[1:] + pts[:1])
            ]
            if min(cross) > 1e-6 or max(cross) < -1e-6:
                report.append(f"{ident} {kind.upper()} 内部有箭头，请移至轮廓外")
    for owner in set(owners.values()) - found:
        warnings.append(
            f"{owner.get('id') or owner.get('data-symbol')} 无法识别选择器轮廓或变换，请核查"
        )


def luminance(color):
    """仅处理明确的 sRGB 实色，无法确定时不给出对比度结论。"""
    value = {"white": "#fff", "black": "#000"}.get(color.lower(), color)
    if not re.fullmatch(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?", value):
        return None
    digits = value[1:]
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)

    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    return sum(
        w * linear(c / 255)
        for w, c in zip((0.2126, 0.7152, 0.0722), bytes.fromhex(digits))
    )


def check_layout(root, bounds, warnings):
    """只比较作者明确标注为同行、同列、同尺寸或有底板的对象。"""
    refs = {}
    colors = {}
    css_fill = any(
        local(e.tag) == "style"
        and re.search(r"\b(?:fill|opacity)\s*:", "".join(e.itertext()), re.I)
        for e in root.iter()
    )

    def visit(el, opaque=True):
        opaque = (
            opaque
            and not el.get("style")
            and all(el.get(k, "1") == "1" for k in ("opacity", "fill-opacity"))
        )
        key = el.get("id")
        if key in bounds and opaque and not css_fill:
            colors[key] = luminance(el.get("fill", ""))
        for child in el:
            visit(child, opaque)

    visit(root)
    for el in root.iter():
        key = el.get("id")
        if key not in bounds:
            continue
        x, y, r, b = bounds[key]
        if local(el.tag) == "rect":
            for attr, values, issue in (
                ("data-row", (y,), "顶边未对齐"),
                ("data-col", (x,), "左边未对齐"),
                ("data-size", (r - x, b - y), "尺寸不一致"),
            ):
                group = el.get(attr)
                if not group:
                    continue
                first, expected = refs.setdefault((attr, group), (key, values))
                delta = max(abs(a - b) for a, b in zip(expected, values))
                if delta > 1:
                    warnings.append(
                        f"{first} 与 {key} {issue}，最大偏差 {delta:.1f} 个用户单位"
                    )
        elif local(el.tag) == "text" and el.get("data-box"):
            bg = el.get("data-box")
            fg, base = colors.get(key), colors.get(bg)
            if fg is not None and base is not None:
                ratio = (max(fg, base) + 0.05) / (min(fg, base) + 0.05)
                if ratio < 3:
                    warnings.append(
                        f"文字 {key} 与底板 {bg} 对比度偏低（{ratio:.2f}:1）"
                    )


def check_routes(root, box, bounds, labels, descriptions, warnings):
    modules = {
        el.get("id")
        for el in root.iter()
        if el.get("data-role") == "module" and local(el.tag) == "rect"
    }
    # 标签底板必须在连线之后、文字之前绘制，且覆盖整个文字框。
    order = {el.get("id"): i for i, el in enumerate(root.iter())}
    plates = {}
    for el in root.iter():
        key = el.get("id")
        if (
            key not in bounds
            or local(el.tag) != "rect"
            or el.get("fill", "").lower() not in WHITE
            or el.get("style")
        ):
            continue
        if (num(el.get("fill-opacity", "1")) or 0) * (
            num(el.get("opacity", "1")) or 0
        ) < 0.9:
            continue
        left, top, right, bottom = bounds[key]
        for label, (x, y, r, b) in labels.items():
            if (
                order[key] < order[label]
                and left <= x
                and top <= y
                and right >= r
                and bottom >= b
            ):
                plates[label] = order[key]
    for el, segments in route_segments(root, box):
        key = el.get("id")
        if key not in bounds:
            continue
        ends = {el.get("data-from"), el.get("data-to")}
        for attr, (x, y) in [
            ("data-from", segments[0][0]),
            ("data-to", segments[-1][1]),
        ]:
            target = el.get(attr)
            if not target:
                continue
            if target not in bounds:
                warnings.append(f"连线 {key} 找不到端点图元 {target}")
                continue
            lft, top, right, bottom = bounds[target]
            outside = math.hypot(
                max(lft - x, 0, x - right), max(top - y, 0, y - bottom)
            )
            inside = min(x - lft, right - x, y - top, bottom - y)
            if outside > 3 or inside > 3:
                issue = "悬空" if outside > 3 else "伸入框内"
                warnings.append(
                    f"连线 {key} 的 {attr} 端{issue}，距 {target} 边界 {max(outside, inside):.1f} 个用户单位"
                )
        # 仅对明确标注的连线检查穿模，避免把图标轮廓和背景装饰当成总线。
        tagged = any(ends) or el.get("data-role") in ("wire", "data", "control", "bus")
        if tagged:
            for (a, b), (c, d) in zip(segments, segments[1:]):
                if b != c:
                    continue
                dx, dy = b[0] - a[0], b[1] - a[1]
                ux, uy = d[0] - c[0], d[1] - c[1]
                if abs(dx * uy - dy * ux) < 1e-6 and dx * ux + dy * uy < 0:
                    warnings.append(f"连线 {key} 在 ({b[0]:g}, {b[1]:g}) 沿原路折返")
                    break
        marked = (
            el.get("marker-end")
            or el.get("marker-start")
            or "marker-" in el.get("style", "")
        )
        if (
            local(el.tag) == "path"
            and not (tagged or marked)
            and segments[0][0] == segments[-1][1]
        ):
            continue
        targets = set(labels)
        if tagged:
            targets.update((modules - ends) & bounds.keys())
        for target in sorted(targets):
            if plates.get(target, -1) > order[key]:
                continue
            left, top, right, bottom = bounds[target]
            for (x, y), (u, v) in segments:
                horizontal = (
                    abs(y - v) < 1e-6
                    and top + 1 < y < bottom - 1
                    and min(max(x, u), right) - max(min(x, u), left) > 1
                )
                vertical = (
                    abs(x - u) < 1e-6
                    and left + 1 < x < right - 1
                    and min(max(y, v), bottom) - max(min(y, v), top) > 1
                )
                if horizontal or vertical:
                    what = "文字" if target in labels else "无关模块"
                    warnings.append(
                        f"连线 {key} 可能穿过{what}：{descriptions[target]}"
                    )
                    break


def approximate(root, box, warnings):
    import unicodedata

    x0, y0, w, h = box

    def visit(el, size=16, anchor="start"):
        if el.get("transform") or local(el.tag) in ("defs", "symbol", "marker"):
            return
        size = num(el.get("font-size"), size)
        anchor = el.get("text-anchor", anchor)
        x, y = num(el.get("x"), 0), num(el.get("y"), 0)
        if local(el.tag) == "text" and not len(el):
            width = size * sum(
                1 if unicodedata.east_asian_width(c) in "WF" else 0.55
                for c in el.text or ""
            )
            x -= width * {"middle": 0.5, "end": 1}.get(anchor, 0)
            y -= 0.85 * size
            height = size
        elif local(el.tag) == "rect":
            width, height = num(el.get("width"), 0), num(el.get("height"), 0)
        else:
            for child in el:
                visit(child, size, anchor)
            return
        if min(x - x0, y - y0, x0 + w - x - width, y0 + h - y - height) < -2:
            warnings.append(
                f"粗估可能超出 viewBox：{el.get('id') or el.text or local(el.tag)}"
            )

    visit(root)


def geometry(root, box, errors, warnings, info):
    if not tools.executable("inkscape"):
        info.append("未安装 Inkscape，仅粗估简单文本和矩形，未完成精确边界检查")
        approximate(root, box, warnings)
        return
    _, _, w, h = box
    # 让查询坐标以画布左上角为原点，每个用户单位对应一个像素。
    root.set("width", str(w))
    root.set("height", str(h))
    tags = {}
    descriptions = {}
    used = {
        el.get(attr)
        for el in root.iter()
        for attr in ("id", "data-box", "data-from", "data-to")
    }
    for i, el in enumerate(root.iter()):
        if (
            local(el.tag)
            not in "text path rect circle ellipse polygon polyline line image use".split()
        ):
            continue
        key = el.get("id") or f"bbox{i}"
        if not el.get("id"):
            while key in used:
                key += "_"
            el.set("id", key)
        tags[key] = local(el.tag)
        label = " ".join("".join(el.itertext()).split()) if tags[key] == "text" else ""
        descriptions[key] = f"{key} {tags[key]}" + (
            f" 「{label[:48]}」" if label else ""
        )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "check.svg"
        ET.ElementTree(root).write(path, encoding="utf-8")
        result = subprocess.run(
            [tools.executable("inkscape"), "--query-all", path],
            timeout=tools.timeout(),
            capture_output=True,
            text=True,
        )
    if result.returncode or not result.stdout.strip():
        info.append("Inkscape 查询失败，跳过边界检查")
        return
    bounds = {}
    labels = {}
    for row in result.stdout.splitlines():
        key, *fields = row.rsplit(",", 4)
        if key not in tags or len(fields) != 4:
            continue
        x, y, width, height = map(float, fields)
        right, bottom = x + width, y + height
        if min(x, y, w - right, h - bottom) < -2:
            margins = zip("左右上下", (-x, right - w, -y, bottom - h))
            excess = "、".join(f"{side} {n:.1f}" for side, n in margins if n > 2)
            warnings.append(
                f"可能超出 viewBox: {descriptions[key]}，{excess} 个用户单位，请内移或扩展画布"
            )
        bounds[key] = (x, y, right, bottom)
        if tags[key] == "text":
            labels[key] = bounds[key]
    if not bounds:
        info.append("Inkscape 未返回图元边界，跳过边界检查")
        return
    # 只检查明确标注归属的文字。嵌套框、框外端口名无法由邻近关系可靠判断。
    owners = {
        el.get("id"): el.get("data-box") for el in root.iter() if el.get("data-box")
    }
    check_selectors(root, box, labels, descriptions, errors, warnings)
    check_layout(root, bounds, warnings)
    check_routes(root, box, bounds, labels, descriptions, warnings)
    for key, (x, y, r, b) in labels.items():
        owner = owners.get(key)
        if owner:
            if owner not in bounds:
                warnings.append(f"{descriptions[key]} 找不到所属框 {owner}")
            else:
                left, top, right, bottom = bounds[owner]
                if min(x - left, y - top, right - r, bottom - b) < -1:
                    warnings.append(f"文字可能超出所属框 {owner}：{descriptions[key]}")
    for (a, (x, y, r, b)), (c, (u, v, s, t)) in itertools.combinations(
        labels.items(), 2
    ):
        if min(r, s) - max(x, u) > 1 and min(b, t) - max(y, v) > 1:
            # 移动第二个包围盒，留 2 个用户单位的空隙。包含时交集宽度并非移出距离。
            moves = [(s - x, "左"), (r - u, "右"), (t - y, "上"), (b - v, "下")]
            distance, direction = min(moves)
            warnings.append(
                f"文字可能重叠: {descriptions[a]}, {descriptions[c]}。"
                f"可将后者向{direction}移 {math.ceil(distance + 2)} 个用户单位，复查邻近元素"
            )


def safe_root(raw, errors=None):
    export = errors is None
    if export:
        errors = []
    if re.search(rb"<!DOCTYPE|<\?xml-stylesheet", raw.replace(b"\0", b""), re.I):
        raise ValueError("不允许外部样式表或 DOCTYPE")
    root = ET.fromstring(raw)
    if local(root.tag) != "svg":
        raise ValueError("根节点必须为 svg")
    for el in root.iter():
        tag = local(el.tag)
        if tag in (
            "script",
            "foreignobject",
            "animate",
            "set",
            "animatetransform",
            "animatemotion",
        ) or (tag == "style" and unsafe("".join(el.itertext()))):
            errors.append(f"不安全的 <{tag}>")
        for attr, value in el.attrib.items():
            name = local(attr)
            if (
                (name in ("href", "src", "base") and not value.strip().startswith("#"))
                or name.startswith("on")
                or unsafe(value)
            ):
                errors.append(f"不安全的属性: {name}={value[:80]}")
    if export and errors:
        raise ValueError(errors[0])
    return root


def inspect(args, errors, warnings, info):
    root = safe_root(args.svg.read_bytes(), errors)
    box = viewbox(root)
    check_hard_rules(root, box, errors, warnings)
    ids = set()
    for el in root.iter():
        tag = local(el.tag)
        key = el.get("id")
        if key is not None:
            if key in ids:
                errors.append(f"重复 id: {key}")
            ids.add(key)
        if tag in ("text", "tspan"):
            label = "".join(el.itertext())
            if args.english_only and CJK.search(label):
                errors.append(f"CJK 文字: {label[:80]}")
            if args.warn_instance_names:
                warnings.extend(
                    f"疑似 RTL 实例名: {token}" for token in INSTANCE.findall(label)
                )
    if not errors:
        check_font_scale(root, box, warnings, getattr(args, "design", False))
    if args.bbox_check and not errors:
        geometry(root, box, errors, warnings, info)
        return not info
    return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", required=True, type=Path)
    parser.add_argument(
        "--english-only",
        action="store_true",
        help="检查常见 CJK 字符，英文用词需人工复核",
    )
    parser.add_argument(
        "--design", action="store_true", help="按工程图原尺寸检查字号，其他校验保持不变"
    )
    for flag in ("warn-instance-names", "bbox-check", "strict"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    errors, warnings, info = [], [], []
    bbox_done = False
    try:
        bbox_done = inspect(args, errors, warnings, info)
    except (
        subprocess.TimeoutExpired,
        ET.ParseError,
        OSError,
        ValueError,
        LookupError,
    ) as exc:
        errors.append(str(exc))
    warnings = list(dict.fromkeys(warnings))
    skipped = ["bbox"] if args.bbox_check and not bbox_done else []
    if skipped and args.strict and not errors:
        errors.extend(info)
    ok = not errors and not (args.strict and warnings)
    print(
        json.dumps(
            dict(
                ok=ok,
                error_count=len(errors),
                warning_count=len(warnings),
                errors=errors,
                warnings=warnings,
                info=info,
                checks_skipped=skipped,
            ),
            ensure_ascii=False,
        )
    )
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
