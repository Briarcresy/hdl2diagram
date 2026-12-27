import math
import re

from .svg_rules import WHITE
from ..common.svg import local, num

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
