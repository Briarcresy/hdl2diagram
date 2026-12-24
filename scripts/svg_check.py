"""检查 SVG 文档与可见文字，按需调用 Inkscape 估算几何问题。"""

import argparse
import itertools
import json
import math
import os
from pathlib import Path
import re
import shutil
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


def check_font_scale(root, box, warnings):
    _, _, w, h = box
    # 极端竖长图不盲目用过宽阈值，常规图直接以 viewBox 宽度作为阅读缩放基准。
    if w <= 0 or h > w * 1.8:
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
                    if not tag_part or tag_part.lower() in ("text", "tspan", "g", "svg"):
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
        tm = re.search(r"scale\(\s*([\d.]+)(?:\s*[,\s]\s*([\d.]+))?\s*\)", el.get("transform", ""))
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
    "fill", "fill-opacity", "opacity", "display", "visibility", "transform",
    "clip-path", "mask", "x", "y", "width", "height", "rx", "ry",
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
            j for j in range(start, len(path))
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
        styles = [values for _, tokens, values in rules if matches_background(tokens, path)]
        styles.append(declarations(el.get("style", "")))
        for values in styles:
            for name, value, priority in values:
                target = important if priority else props
                target[name] = value
        props.update(important)
        if props.get("display") == "none" or tag not in ("svg", "g") and props.get("visibility") in (
            "hidden",
            "collapse",
        ):
            return None
        if (
            any(
                props.get(k, "none") != "none"
                for k in ("transform", "clip-path", "mask")
            )
            or not opaque(props.get("opacity", "1"))
        ):
            raise ValueError(
                "无法确认纯白背景，请将不透明白底矩形置于根节点下，避免变换或裁剪"
            )
        if tag in ("g", "svg"):
            for child in el:
                result = visit(
                    child, {k: props[k] for k in ("fill", "fill-opacity", "visibility") if k in props}, path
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


def geometry(root, box, warnings, info):
    if not shutil.which("inkscape"):
        info.append("未安装 Inkscape，跳过边界检查")
        return
    _, _, w, h = box
    # 让查询坐标以画布左上角为原点，每个用户单位对应一个像素。
    root.set("width", str(w))
    root.set("height", str(h))
    tags = {}
    descriptions = {}
    used = {el.get("id") for el in root.iter()}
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
        descriptions[key] = f"{key} {tags[key]}" + (f" 「{label[:48]}」" if label else "")
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "check.svg"
        ET.ElementTree(root).write(path, encoding="utf-8")
        result = subprocess.run(
            ["inkscape", "--query-all", path],
            timeout=int(os.getenv("RTL2DIAGRAM_TIMEOUT", "180")),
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


def inspect(args, errors, warnings, info):
    raw = args.svg.read_bytes()
    if re.search(rb"<!DOCTYPE|<\?xml-stylesheet", raw.replace(b"\0", b""), re.I):
        raise ValueError("不允许外部样式表或 DOCTYPE")
    root = ET.fromstring(raw)
    if local(root.tag) != "svg":
        raise ValueError("根节点必须为 svg")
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
        if tag == "script" or (tag == "style" and unsafe("".join(el.itertext()))):
            errors.append(f"不安全的 <{tag}>")
        for attr, value in el.attrib.items():
            name = local(attr)
            if (
                (name in ("href", "src", "base") and not value.strip().startswith("#"))
                or name.startswith("on")
                or unsafe(value)
            ):
                errors.append(f"不安全的属性: {name}={value[:80]}")
        if tag in ("text", "tspan"):
            label = "".join(el.itertext())
            if args.english_only and CJK.search(label):
                errors.append(f"CJK 文字: {label[:80]}")
            if args.warn_instance_names:
                warnings.extend(
                    f"疑似 RTL 实例名: {token}" for token in INSTANCE.findall(label)
                )
    if not errors:
        check_font_scale(root, box, warnings)
    if args.bbox_check and not errors:
        geometry(root, box, warnings, info)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--svg", required=True, type=Path)
    for flag in ("english-only", "warn-instance-names", "bbox-check", "strict"):
        parser.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    errors, warnings, info = [], [], []
    try:
        inspect(args, errors, warnings, info)
    except (
        subprocess.TimeoutExpired,
        ET.ParseError,
        OSError,
        ValueError,
        LookupError,
    ) as exc:
        errors.append(str(exc))
    warnings = list(dict.fromkeys(warnings))
    skipped = ["bbox"] if args.bbox_check and (info or errors) else []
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
