"""检查 SVG 文档与可见文字，按需调用 Inkscape 估算几何问题。"""

import argparse
import itertools
import json
import math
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


def geometry_fallback(root, box, warnings, info):
    """无 Inkscape 时的纯 Python 静态包围盒估算（检查越界与明显文字重叠）。"""
    info.append("未安装 Inkscape，已启用内置静态边界估算（建议配合 export_png.py 渲染目检）")
    bx, by, w, h = box
    vx2, vy2 = bx + w, by + h
    labels = {}

    def _f(val, default=0.0):
        try:
            return float(re.match(r"^\s*([+-]?[\d.]+)", str(val)).group(1))
        except Exception:
            return default

    def _walk(el, tx, ty, idx_ref):
        tag = local(el.tag)
        if tag in ("defs", "style", "title", "desc", "marker", "clippath", "mask"):
            return
        tr = el.get("transform", "")
        tm = re.search(r"translate\(\s*([+-]?[\d.]+)(?:[\s,]+([+-]?[\d.]+))?\s*\)", tr)
        if tm:
            tx += float(tm.group(1))
            ty += float(tm.group(2) or 0.0)
        # 若存在旋转/缩放则跳过该子树估算，避免误报
        if re.search(r"\b(?:rotate|scale|matrix|skew[XY])\s*\(", tr):
            return

        bbox = None
        desc = ""
        if tag == "rect":
            x, y = _f(el.get("x", 0)) + tx, _f(el.get("y", 0)) + ty
            rw, rh = _f(el.get("width", 0)), _f(el.get("height", 0))
            if rw > 0 and rh > 0:
                bbox = (x, y, x + rw, y + rh)
                desc = f"{el.get('id') or f'rect{idx_ref[0]}'} rect"
        elif tag == "circle":
            cx, cy, r = _f(el.get("cx", 0)) + tx, _f(el.get("cy", 0)) + ty, _f(el.get("r", 0))
            if r > 0:
                bbox = (cx - r, cy - r, cx + r, cy + r)
                desc = f"{el.get('id') or f'circle{idx_ref[0]}'} circle"
        elif tag == "text":
            txt = " ".join("".join(el.itertext()).split())
            if txt:
                x, y = _f(el.get("x", 0)) + tx, _f(el.get("y", 0)) + ty
                fs = parse_font_size(el.get("font-size")) or 11.0
                anchor = (el.get("text-anchor") or "start").strip().lower()
                est_w = max(fs * 0.5, len(txt) * fs * 0.54)
                est_h = fs * 1.05
                if anchor == "middle":
                    x1, x2 = x - est_w / 2.0, x + est_w / 2.0
                elif anchor == "end":
                    x1, x2 = x - est_w, x
                else:
                    x1, x2 = x, x + est_w
                y1, y2 = y - fs * 0.82, y + fs * 0.23
                bbox = (x1, y1, x2, y2)
                key = el.get("id") or f"text{idx_ref[0]}"
                desc = f"{key} text 「{txt[:48]}」"
                labels[key] = (bbox, desc)

        idx_ref[0] += 1
        if bbox is not None:
            x1, y1, x2, y2 = bbox
            if min(x1 - bx, y1 - by, vx2 - x2, vy2 - y2) < -2:
                margins = zip("左右上下", (bx - x1, x2 - vx2, by - y1, y2 - vy2))
                excess = "、".join(f"{side} {n:.1f}" for side, n in margins if n > 2)
                warnings.append(
                    f"可能超出 viewBox (估算): {desc}，{excess} 个用户单位，请内移或扩展画布"
                )
        for child in el:
            _walk(child, tx, ty, idx_ref)

    _walk(root, 0.0, 0.0, [0])

    for (a, ((x, y, r, b), da)), (c, ((u, v, s, t), dc)) in itertools.combinations(labels.items(), 2):
        # 保守阈值（> 3px），避免估算宽度带来的误报
        if min(r, s) - max(x, u) > 3 and min(b, t) - max(y, v) > 3:
            moves = [(s - x, "左"), (r - u, "右"), (t - y, "上"), (b - v, "下")]
            distance, direction = min(moves)
            warnings.append(
                f"文字可能重叠 (估算): {da}, {dc}。"
                f"可将后者向{direction}移 {math.ceil(distance + 2)} 个用户单位，复查邻近元素"
            )


def geometry(root, box, warnings, info):
    if not shutil.which("inkscape"):
        geometry_fallback(root, box, warnings, info)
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
            ["inkscape", "--query-all", path], capture_output=True, text=True
        )
    if result.returncode:
        info.append("Inkscape 查询失败，跳过边界检查")
        return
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
        if tags[key] == "text":
            labels[key] = (x, y, right, bottom)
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
    if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
        raise ValueError("根节点必须为 svg")
    box = viewbox(root)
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
        for el in root.iter():
            if local(el.tag) == "text":
                txt = " ".join("".join(el.itertext()).split())
                if len(txt) >= 52 and not re.match(r"^\([a-z]\)\s", txt, re.I):
                    warnings.append(
                        f"疑似过长解释性文字 ({len(txt)} 字符): 「{txt[:48]}…」——架构图建议只留结构短名，解释放入图注"
                    )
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
    except (ET.ParseError, OSError, ValueError, LookupError) as exc:
        errors.append(str(exc))
    warnings = list(dict.fromkeys(warnings))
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
            ),
            ensure_ascii=False,
        )
    )
    return int(not ok)


if __name__ == "__main__":
    raise SystemExit(main())
