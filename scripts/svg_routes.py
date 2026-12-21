"""对简单 SVG 走线做启发式检查，坐标与 Inkscape 查询结果对齐。"""

import re
from itertools import combinations
from math import hypot

NUMBER = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"


def points(el, tag):
    if tag == "line":
        return [(float(el.get("x" + i, 0)), float(el.get("y" + i, 0))) for i in "12"]
    if tag == "polyline":
        nums = list(map(float, re.findall(NUMBER, el.get("points", ""))))
        return list(zip(nums[::2], nums[1::2]))
    tokens = re.findall(NUMBER + "|[a-zA-Z]", el.get("d", ""))
    x = y = i = 0
    cmd = ""
    result = []
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
        if not cmd or cmd not in "MmLlHhVv" or (result and cmd in "Mm"):
            return []
        if cmd not in "Vv":
            x = float(tokens[i]) + (x if cmd.islower() else 0)
            i += 1
        if cmd not in "Hh":
            y = float(tokens[i]) + (y if cmd.islower() else 0)
            i += 1
        result.append((x, y))
        if cmd in "Mm":
            cmd = "l" if cmd == "m" else "L"
    return result


def distance(p, rect):
    x, y = p
    a, b, c, d = rect
    if a <= x <= c and b <= y <= d:
        return min(x - a, c - x, y - b, d - y)
    return hypot(max(a - x, 0, x - c), max(b - y, 0, y - d))


def crosses(p, q, box):
    # 按 x、y 两个坐标区间裁剪线段，忽略擦边。
    lo, hi = 0, 1
    for a, b, left, right in zip(p, q, box[:2], box[2:]):
        if a == b:
            if not left + 1 < a < right - 1:
                return False
        else:
            u, v = sorted(((left + 1 - a) / (b - a), (right - 1 - a) / (b - a)))
            lo, hi = max(lo, u), min(hi, v)
    return hi > lo


def check_routes(root, box, bounds, labels, warnings, info):
    x0, y0, w, h = box
    rules = {}
    skipped = 0
    targets = []
    wires = []
    for style in root.findall(".//{*}style"):
        for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", style.text or ""):
            for selector in selectors.split(","):
                rules[selector.strip()] = body

    def visit(el, style="", transformed=False):
        nonlocal skipped
        tag = el.tag.split("}")[-1]
        if tag in ("defs", "marker", "clipPath", "mask", "symbol"):
            return
        key = el.get("id")
        transformed = transformed or bool(el.get("transform"))
        style += (
            ";"
            + ";".join(
                rules.get(s, "")
                for s in [
                    tag,
                    "#" + str(key),
                    *["." + c for c in el.get("class", "").split()],
                ]
            )
            + ";"
            + el.get("style", "")
        )
        if (
            tag in ("rect", "circle", "ellipse", "polygon", "use", "image")
            and key in bounds
        ):
            targets.append(bounds[key])
        if tag in ("line", "path", "polyline"):
            ends = [
                i
                for i, name in [(0, "marker-start"), (-1, "marker-end")]
                if "url(" in el.get(name, "")
                or re.search(name + r"\s*:\s*url\(", style)
            ]
            if (
                ends
                or el.get("data-wire") == "true"
                or (
                    el.get("stroke", "none") != "none"
                    and not el.get("d", "").rstrip().lower().endswith("z")
                )
            ):
                try:
                    pts = [] if transformed else points(el, tag)
                except (IndexError, ValueError):
                    pts = []
                if len(pts) < 2:
                    skipped += 1
                else:
                    wires.append(
                        (
                            key,
                            [(x - x0, y - y0) for x, y in pts],
                            ends,
                            el.get("data-role"),
                        )
                    )
        for child in el:
            visit(child, style, transformed)

    visit(root)
    if skipped:
        info.append(f"跳过 {skipped} 条变换、曲线或复杂走线，需目视检查")
    segments = []
    for key, pts, ends, role in wires:
        for end in ends:
            p = pts[end]
            # 靠近页脚、指向同行说明的独立短线通常是图例。
            if (
                len(pts) == 2
                and pts[0][1] == pts[1][1]
                and p[1] > 0.88 * h
                and any(
                    0 < a - p[0] < 20 and b <= p[1] <= d
                    for a, b, _, d in labels.values()
                )
            ):
                continue
            gap = min(distance(p, r) for r in [(0, 0, w, h), *targets])
            if (
                role not in ("external", "legend")
                and gap > 6
                and min(p[0] / w, p[1] / h, 1 - p[0] / w, 1 - p[1] / h) > 0.06
            ):
                warnings.append(
                    f"疑似悬空箭头 {key} {p}，距最近边界 {gap:.1f}，请对齐目标端口"
                )
        for p, q in zip(pts, pts[1:]):
            if p == q:
                continue
            for name, rect in labels.items():
                if crosses(p, q, rect):
                    warnings.append(
                        f"疑似穿字 {key} → {name}，请移动线段 {p} 至 {q} 或核实标签底衬"
                    )
            segments.append((key, p, q))
    for (a, p, q), (b, r, s) in combinations(segments, 2):
        dx, dy = q[0] - p[0], q[1] - p[1]
        length = hypot(dx, dy)
        if length < 6 or any(
            abs(dx * (y - p[1]) - dy * (x - p[0])) > 0.5 * length for x, y in (r, s)
        ):
            continue
        u, v = sorted(((x - p[0]) * dx + (y - p[1]) * dy) / length for x, y in (r, s))
        overlap = min(length, v) - max(0, u)
        if overlap >= 6:
            warnings.append(
                f"疑似连线重叠 {a} 与 {b} 共 {overlap:.1f}，请分轨或合并共享主干"
            )
