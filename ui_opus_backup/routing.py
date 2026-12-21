"""在整数网格上完成正交避障布线（每个网格单位对应 10 像素）。

设计要点：
  - 走线只沿水平或垂直网格线前进，模块框内部整体视为障碍，杜绝穿框；
  - 不同走线允许垂直交叉（由渲染端绘制跨越留白），但禁止共线、借道与共用弯点；
  - 标签沿线段试排，自动避开模块框、既有走线、分组徽章与其他文字，保证零文字重叠。

本模块只依赖 Python 标准库，可被同目录下的 render_diagram.py 直接导入。
"""

from heapq import heappop, heappush
from itertools import count

DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def intersects(a, b):
    """两个矩形内部是否相交（仅边缘相切不算重叠）。"""
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def bounds(points, pad=0):
    """返回点集的外接矩形，可整体外扩 pad。"""
    xs, ys = zip(*points)
    return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad


def simplify(path):
    """合并直线上连续的单位步长，仅保留端点与转弯点。"""
    result = []
    for p in path:
        if len(result) >= 2 and any(result[-2][i] == result[-1][i] == p[i] for i in (0, 1)):
            result.pop()
        result.append(p)
    return result


class Router:
    """多源多目标寻路布线器。允许正交跨越直线段，禁止借道、穿框与共用弯点。"""

    def __init__(self, width, height):
        self.width, self.height = width, height
        self.blocked = set()
        self.tracks = {}
        self.busy_ports = set()
        self.rectangles = []
        self.lines = []
        self.frames = set()

    def frame(self, x0, y0, x1, y1):
        """登记分区边框：允许导线垂直穿过，并阻止标签压在边框线上。"""
        for x in range(x0, x1 + 1):
            self.frames.update(((x, y0, 0), (x, y1, 0)))
        for y in range(y0, y1 + 1):
            self.frames.update(((x0, y, 1), (x1, y, 1)))
        for y in [y0, y1]:
            self.rectangles.append((x0, y - 0.13, x1, y + 0.13))

    def obstacle(self, rect):
        """登记障碍矩形：阻断内部网格点，并禁止标签压在其上。"""
        self.rectangles.append(rect)
        x0, y0, x1, y1 = rect
        for x in range(int(x0), int(x1) + 1):
            for y in range(int(y0), int(y1) + 1):
                self.blocked.add((x, y))

    def reserve(self, rect):
        """只登记标签与装饰的避让区域，不阻断走线网格。"""
        self.rectangles.append(rect)

    def ports(self, box):
        """列出模块四边的可用端口。每项给出框外锚点、框边接点与偏心代价，优先使用靠近中心的接点。"""
        if isinstance(box, tuple):
            x, y = box
            return {(x + (1 if x == 0 else -1), y): ((x, y), 0)}
        options = {}
        for side, dx in ((box.x, -1), (box.right, 1)):
            for y in range(box.y + 1, box.bottom):
                options[side + dx, y] = ((side, y), abs(y - box.cy) / box.h * 5)
        for side, dy in ((box.y, -1), (box.bottom, 1)):
            for x in range(box.x + 1, box.right):
                options[x, side + dy] = ((x, side), abs(x - box.cx) / box.w * 6)
        for p, (end, score) in list(options.items()):
            if p in self.blocked or p in self.tracks or end in self.busy_ports:
                del options[p]
                continue
            gap = min((abs(x - end[0]) + abs(y - end[1]) for x, y in self.busy_ports), default=4)
            options[p] = (end, score + max(0, 3 - gap) * 4)
        return options

    def route(self, source, target, preferred=None):
        """在 source 与 target（模块框或边界端点）之间搜索代价最低的正交路径。"""
        starts, goals = self.ports(source), self.ports(target)
        if not starts or not goals:
            raise ValueError("模块端口不足，请增大布局网格中的模块尺寸或间距")
        if preferred:
            axis, pos = preferred
            for options in [starts, goals]:
                for p, (end, cost) in options.items():
                    options[p] = (end, cost + min(15, abs(end[axis] - pos) * 4))
        x0, y0, x1, y1 = bounds(goals)
        queue, previous, costs = [], {}, {}
        serial = count()

        def push(p, axis, cost, parent):
            state = p, axis
            if costs.get(state, float("inf")) <= cost:
                return
            previous[state], costs[state] = parent, cost
            x, y = p
            distance = max(0, x0 - x, x - x1) + max(0, y0 - y, y - y1)
            heappush(queue, (cost + distance, next(serial), cost, state))

        for p, (end, score) in starts.items():
            push(p, int(end[0] == p[0]), score, None)
        best, finish = float("inf"), None
        while queue:
            estimate, _, cost, state = heappop(queue)
            if estimate >= best:
                break
            if cost != costs[state]:
                continue
            (x, y), axis = state
            point = x, y
            if point in goals and point not in self.tracks:
                end, score = goals[point]
                total = cost + score + 9 * (axis != int(end[0] == x))
                if total < best and (source is not target or point not in starts or previous[state]):
                    finish, best = state, total
            for dx, dy in DIRECTIONS:
                p = x + dx, y + dy
                if not (0 < p[0] < self.width and 0 < p[1] < self.height):
                    continue
                if p in self.blocked:
                    continue
                new_axis = int(dx == 0)
                turn = new_axis != axis
                if turn and point in self.tracks:
                    continue
                if p in self.tracks and self.tracks[p] != 1 - new_axis:
                    continue
                push(
                    p,
                    new_axis,
                    cost + 1 + 9 * turn + 13 * (p in self.tracks) + 2 * ((x, y, new_axis) in self.frames),
                    state,
                )
        if finish is None:
            raise ValueError("未找到可用的正交通道，请增大模块间距")
        path = [goals[finish[0]][0]]
        while finish is not None:
            path.append(finish[0])
            finish = previous[finish]
        path.append(starts[path[-1]][0])
        path.reverse()
        self.busy_ports.update((path[0], path[-1]))
        for a, b, c in zip(path, path[1:], path[2:]):
            # 交叉点和拐点都不可再用，端口邻格为箭头留白。
            axis = 0 if a[1] == c[1] else 1 if a[0] == c[0] else 2
            self.tracks[b] = 2 if b in self.tracks or a == path[0] or c == path[-1] else axis
        points = simplify(path)
        self.lines.extend(bounds([a, b], 0.22) for a, b in zip(points, points[1:]))
        return points

    def label(self, points, width, slash, gap=1.16):
        """在水平段上方/下方或竖直段两侧试排标签，避开模块、走线、分区边框与已放文字。

        返回 (标签中心 x, 标签中心 y, 斜杠锚点 x, 斜杠锚点 y, 是否水平段)，单位均为网格。
        """
        candidates = []
        for a, b in zip(points, points[1:]):
            x0, y0, x1, y1 = bounds([a, b])
            horizontal = y0 == y1
            length = x1 - x0 if horizontal else y1 - y0
            for k in range(2, int(length * 2) - 1):
                x = x0 + k / 2 if horizontal else x0
                y = y0 if horizontal else y0 + k / 2
                for side in (-1, 1):
                    cx = x if horizontal else x + side * (width / 2 + 0.62)
                    cy = y + side * gap if horizontal else y
                    rect = (cx - width / 2, cy - 0.88, cx + width / 2, cy + 0.88)
                    if (
                        rect[0] < 0.2
                        or rect[1] < 0.2
                        or rect[2] > self.width - 0.2
                        or rect[3] > self.height - 0.2
                    ):
                        continue
                    score = (
                        abs(k - length) / 2
                        + 2 * (not horizontal)
                        + (side == 1 and horizontal)
                        + max(0, width - length)
                        - min(length, 12) * 0.3
                    )
                    candidates.append((score, rect, cx, cy, x, y, horizontal))
        for _, rect, cx, cy, x, y, horizontal in sorted(candidates):
            if any(intersects(rect, other) for other in self.rectangles + self.lines):
                continue
            tick = (x - 0.62, y - 0.62, x + 0.62, y + 0.62)
            if slash and (
                any(intersects(tick, obj) for obj in self.rectangles)
                or sum(intersects(tick, line) for line in self.lines) > 1
            ):
                continue
            self.rectangles.append(rect)
            if slash:
                self.rectangles.append(tick)
            return cx, cy, x, y, horizontal
        return None

    def vertical_label(self, points, length):
        """横排空间不足时，在竖向线段旁放置旋转 90 度的竖排标签。"""
        for a, b in zip(points, points[1:]):
            if a[0] != b[0] or abs(a[1] - b[1]) < length + 2:
                continue
            x, cy = a[0], (a[1] + b[1]) / 2
            for cx in (x - 1.25, x + 1.25):
                rect = (cx - 0.88, cy - length / 2, cx + 0.88, cy + length / 2)
                if rect[0] < 0 or rect[2] > self.width:
                    continue
                tick = (x - 0.62, cy - 0.62, x + 0.62, cy + 0.62)
                if any(intersects(rect, other) for other in self.rectangles + self.lines):
                    continue
                if sum(intersects(tick, other) for other in self.rectangles + self.lines) > 1:
                    continue
                self.rectangles.extend([rect, tick])
                return cx, cy, x, cy, False
        return None
