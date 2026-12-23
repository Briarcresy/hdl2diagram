"""按数据流分列、端口排序和正交布线。空间不足时用可检索的网络标号。"""

from collections import Counter, defaultdict
from dataclasses import dataclass, field
import math
from statistics import mean
import textwrap

if __package__:
    from .rtl_timing import name_role
else:
    from rtl_timing import name_role


def signal_kind(pin):
    if (pin["width"] or 1) > 1 or pin.get("unpacked_dims"):
        return "bus"
    if pin.get("signal_role"):
        return pin["signal_role"]
    if pin["width"] == 1 and pin["kind"] == "net":
        return name_role(pin["label"]) or "single"
    return "single"


def port_text(pin):
    mark = " ?" if pin.get("pending") else " ↔" if pin["dir"] == "io" else ""
    return port_declaration(pin) + mark


def port_declaration(pin):
    if pin["kind"] == "slice" and pin["label"] == pin["name"]:
        width = pin["width"]
        suffix = (
            f" · {width}b" if width and width > 1 and ":" not in pin["name"] else ""
        )
        return pin["name"] + suffix
    if pin.get("unpacked_dims"):
        elem = pin["element_range"]
        if not elem:
            elem = str(pin["element_bits"] or "?") + "b"
        elif not elem.startswith("["):
            elem = "[" + elem + "]"
        return pin["name"] + " " + "".join(pin["unpacked_dims"]) + " × " + elem
    suffix = pin["range"]
    if suffix and not suffix.startswith("["):
        suffix = f"[{suffix}]"
    if not suffix and pin["width"] and pin["width"] > 1:
        suffix = f"[{pin['width'] - 1}:0]"
    return pin["name"] + (" " + suffix if suffix else "")


def lines(text, cols=48):
    return textwrap.wrap(
        text,
        width=cols,
        break_on_hyphens=False,
        replace_whitespace=False,
        drop_whitespace=False,
    ) or [""]


def side(pin):
    return int(pin["dir"] == "out")


@dataclass
class Block:
    node: dict
    width: int = 0
    height: int = 0
    head: int = 0
    x: int = 0
    y: int = 0
    col: int = 0
    ports: list = field(default_factory=lambda: [[], []])
    offsets: dict = field(default_factory=dict)

    def size(self):
        n = self.node
        for p in n["pins"]:
            self.ports[side(p)].append(p)
        # 每个端口独占一行。不同名的实参在原端口名下方另起一行。
        widths = []
        for pins in self.ports:
            sizes = [len(port_text(p)) for p in pins]
            sizes += [len(line) for p in pins for line in lines(p["label"])]
            widths.append(36 + 9 * max(sizes) if pins else 0)
        title = 10 * len(n["name"]) + 44 + (78 if n["child_page"] else 0)
        extra = lines(n["type"]) + [s for p in n["params"] for s in lines(p)]
        if n["kind"] == "instance" and n["source"]:
            extra.extend(lines(n["source"]))
        self.head = 50 + len(extra) * 20
        self.width = max(180, sum(widths), title, 44 + 9 * max(map(len, extra)))
        self.height = (
            self.head
            + 20
            + max(sum(self.pitch(p) for p in pins) for pins in self.ports)
        )

    @staticmethod
    def pitch(pin):
        return 40 + (
            0 if pin["label"] == pin["name"] else 20 * (len(lines(pin["label"])) - 1)
        )

    def anchor(self, pin):
        return (self.x + side(pin) * self.width, self.y + self.offsets[pin["id"]])


def stage_chain(blocks, graph):
    """寻找时序实例之间的主要前向通路。只作布局提示，不推断流水延迟。"""
    clocked = [k for k, b in blocks.items() if b.node.get("has_clocked_logic")]
    if len(clocked) < 3:
        return []
    # 穿过短的局部赋值链。单条反馈线不足以决定列次。
    links = Counter()
    for start in clocked:
        todo = [(start, math.inf, 0)]
        while todo:
            key, strength, depth = todo.pop()
            for end, weight in graph.get(key, {}).items():
                if end == start:
                    continue
                w = min(strength, weight)
                node = blocks[end].node
                if node.get("has_clocked_logic"):
                    links[start, end] += w
                elif depth < 2 and node["kind"] == "logic" and node["name"] == "assign":
                    todo.append((end, w, depth + 1))
    forward, backward = {}, {}
    for (a, b), weight in links.most_common():
        if weight < 6:
            break
        if a not in forward and b not in backward and weight > links[b, a]:
            forward[a], backward[b] = b, a
    longest = []
    for k in clocked:
        if k in backward:
            continue
        path = [k]
        while path[-1] in forward:
            path.append(forward[path[-1]])
        if len(path) > len(longest):
            longest = path
    return longest if 3 <= len(longest) <= 10 else []


def stage_windows(chain, ranks, graph, incoming, mid):
    """保留相邻时序实例之间的组合逻辑。长回路与无明确位次的节点自由布局。"""
    other = set(mid) - set(chain)

    def reachable(start, edges):
        found = set()
        front = {start}
        for _ in range(2):
            front = {b for a in front for b in edges.get(a, {}) if b in other}
            found.update(front)
        return found

    windows = defaultdict(list)
    for a, b in zip(chain, chain[1:]):
        for k in reachable(a, graph) & reachable(b, incoming):
            windows[k].append((ranks[a], ranks[b]))
    if chain:
        last = chain[-1]
        for k in graph.get(last, {}):
            if k in other and k not in windows:
                windows[k].append((ranks[last], ranks[last] + 1))
    return {k: w[0] for k, w in windows.items() if len(w) == 1}


def place_columns(blocks, graph, incoming, left, mid, right, fixed):
    """尽量将互连较多的实例放在相邻列。约束列高，给环路和同列连线预留代价。"""
    if not mid:
        if any(fixed):
            raise ValueError("空图没有可定位的实例")
        return []
    weights = {k: blocks[k].height + 48 for k in mid}
    total = sum(weights.values())
    count = min(len(mid), max(2, round(math.sqrt(total / 440))))
    if not any(a in weights and b in weights for a in graph for b in graph[a]):
        count = min(len(mid), max(1, math.ceil(total / 4800)))
    chain = stage_chain(blocks, graph) if not fixed else []
    if fixed:
        count = len(fixed)
    elif chain:
        count = min(len(mid), max(count, len(chain) + 1))
    target = max(max(weights.values()), total / count)
    ranks = {**dict.fromkeys(left, -1), **dict.fromkeys(right, count)}
    heights = [0] * count
    locked = {}
    if chain:
        # 列数充足时，在末端给输出逻辑留一列。
        end = max(len(chain) - 1, count - 2)
        for i, key in enumerate(chain):
            locked[key] = round(i * end / (len(chain) - 1))
    for i, col in enumerate(fixed):
        for name in col:
            found = [
                k
                for k in mid
                if blocks[k].node["name"] == name
                and blocks[k].node["kind"] == "instance"
            ]
            if len(found) != 1 or found[0] in locked:
                raise ValueError(f"无法唯一指定实例位置：{name}")
            locked[found[0]] = i

    windows = stage_windows(chain, locked, graph, incoming, mid)

    def distance(k, c):
        if k not in windows:
            return 0
        low, high = windows[k]
        return 15 * max(low - c, c - high, 0)

    def cost(d):
        return 0 if d == 1 else 1 + abs(d - 1) * 0.18 + (0.55 if d <= 0 else 0)

    def score(k, c):
        wires = sum(w * cost(c - ranks[a]) for a, w in incoming[k].items())
        wires += sum(w * cost(ranks[b] - c) for b, w in graph[k].items())
        wires += distance(k, c)
        load = (heights[c] + weights[k]) / target
        return wires + 3 * max(load - 0.8, 0) ** 2 + 12 * max(
            load - 1.1, 0
        ) ** 2, heights[c]

    # 不同初排分别做局部改进，再取连线代价与列高的折中结果。
    best = None
    for seed in (0, 1, 2, 3):
        heights = [0] * count
        for idx, k in enumerate(mid):
            col = (
                int(sum(heights) * count / total),
                idx % count,
                idx * count // len(mid),
                count // 2,
            )[seed]
            col = locked.get(k, col)
            ranks[k] = col
            heights[col] += weights[k]
        for _ in range(8):
            changed = False
            for k in sorted(mid, key=lambda key: -weights[key]):
                if k in locked:
                    continue
                old = ranks[k]
                heights[old] -= weights[k]
                col = min(range(count), key=lambda c: score(k, c))
                changed |= old != col
                ranks[k] = col
                heights[col] += weights[k]
            if not changed:
                break
        value = sum(
            w * cost(ranks[b] - ranks[a]) for a in graph for b, w in graph[a].items()
        )
        value += sum(12 * max(0, h / target - 1.1) ** 2 for h in heights)
        value += sum(distance(k, ranks[k]) for k in windows)
        if best is None or value < best[0]:
            best = (value, ranks.copy())
    ranks = best[1]
    rows = [[] for _ in range(count)]
    for k in mid:
        rows[ranks[k]].append(k)
    # 让与相邻列有连接的模块在垂直方向上尽量靠近。
    for order in (range(1, count), range(count - 2, -1, -1)):
        for i in order:
            j = i - 1 if order.step == 1 else i + 1
            y = {k: n for n, k in enumerate(rows[j])}

            def neighbor(k):
                links = incoming[k] if j < i else graph[k]
                pairs = [(y[t], w) for t, w in links.items() if t in y]
                return (
                    sum(a * w for a, w in pairs) / sum(w for _, w in pairs)
                    if pairs
                    else math.inf
                )

            rows[i].sort(key=neighbor)
    for col, group in enumerate(fixed):
        priority = {name: i for i, name in enumerate(group)}
        rows[col].sort(key=lambda k: priority.get(blocks[k].node["name"], len(group)))
    return rows


def layers(view, owner, pins, fixed):
    """多位数据通路优先。边界单列，时钟、复位和大量扇出不参与排序。"""
    blocks = {n["id"]: Block(n) for n in view["nodes"]}
    for block in blocks.values():
        block.size()
    graph = defaultdict(lambda: defaultdict(int))
    incoming = defaultdict(dict)
    for net in view["nets"]:
        if len(net["pins"]) > 8:
            continue
        for source in net["pins"]:
            p = pins[source]
            if p["dir"] != "out" or signal_kind(p) in ("clock", "reset"):
                continue
            a = owner[source]
            for dest in net["pins"]:
                b = owner[dest]
                if pins[dest]["dir"] == "in" and a != b:
                    graph[a][b] += 3 if signal_kind(p) == "bus" else 1
                    incoming[b][a] = graph[a][b]
    left, mid, right = [], [], []
    for k, b in blocks.items():
        if b.node["kind"] != "boundary":
            mid.append(k)
        elif b.node["type"] == "Output":
            right.append(k)
        else:
            left.append(k)
    rows = place_columns(blocks, graph, incoming, left, mid, right, fixed)
    grouped = [[blocks[k] for k in group] for group in [left, *rows, right] if group]
    for i, group in enumerate(grouped):
        for b in group:
            b.col = i
    return grouped, blocks


def place_y(columns, blocks, owner, nets):
    # 相邻列错开半个小网格，避免两条不同的水平线恰好重叠。
    heights = [sum(b.height + 48 for b in group) - 48 for group in columns]
    height = max(heights, default=100)
    for col, group in enumerate(columns):
        gap = min(200, (height - heights[col]) // max(1, len(group) - 1))
        y = (height - heights[col] - gap * (len(group) - 1)) // 2
        for b in group:
            b.y = 20 * round(y / 20) + 10 * (col % 2)
            y += b.height + 48 + gap
            for items in b.ports:
                offset = b.head + 30
                for p in items:
                    b.offsets[p["id"]] = offset
                    offset += b.pitch(p)

    # 模块内按定义顺序保留端口，先按相邻实例位置排列边界信号。
    def neighbor(p):
        order = [
            blocks[owner[i]].y + blocks[owner[i]].offsets[i]
            for i in nets.get(p["net"], [])
            if owner[i] != owner[p["id"]]
        ]
        return mean(order) if order else math.inf

    for b in blocks.values():
        if b.node["kind"] == "boundary":
            for items in b.ports:
                items.sort(key=neighbor)
                offset = b.head + 30
                for p in items:
                    b.offsets[p["id"]] = offset
                    offset += b.pitch(p)
    # 顶层一对一端口尽量直连。相连端口同高时允许合并拐点，其余行继续错开。
    for b in blocks.values():
        if b.node["kind"] != "boundary" or len(columns[b.col]) != 1 or all(b.ports):
            continue
        for bank in b.ports:
            if not bank:
                continue
            desired = []
            for p in bank:
                others = [
                    i for i in nets.get(p["net"], []) if owner[i] != owner[p["id"]]
                ]
                if not others or any(
                    abs(blocks[owner[i]].col - b.col) != 1 for i in others
                ):
                    break
                t = neighbor(p)
                if len(others) > 1:
                    t = round((t - 10 * (b.col % 2)) / 20) * 20 + 10 * (b.col % 2)
                desired.append(int(t))
            if len(desired) != len(bank) or desired[0] < b.head + 30:
                continue
            if any(v - u < b.pitch(p) for u, v, p in zip(desired, desired[1:], bank)):
                continue
            b.y = desired[0] - b.head - 30
            for p, target in zip(bank, desired):
                b.offsets[p["id"]] = target - b.y
            b.height = desired[-1] - b.y + b.pitch(bank[-1]) - 10
    return height + 20


def layout(view, fixed=()):
    pins = {p["id"]: p for n in view["nodes"] for p in n["pins"]}
    owner = {p["id"]: n["id"] for n in view["nodes"] for p in n["pins"]}
    nets = {w["id"]: w["pins"] for w in view["nets"]}
    columns, blocks = layers(view, owner, pins, fixed)
    height = place_y(columns, blocks, owner, nets)
    groups = {}
    across = {w["id"] for w in view["nets"] if w.get("peers")}
    long = []
    labels = []
    for wire, members in nets.items():
        ends = [pins[k] for k in members]
        span = defaultdict(list)
        for p in ends:
            b = blocks[owner[p["id"]]]
            span[b.col + side(p)].append(p)
        if (
            wire in across
            or len(ends) < 2
            or len(ends) > 6
            or sum(p["dir"] == "out" for p in ends) != 1
            or any(p["dir"] not in ("in", "out") or p["kind"] == "slice" for p in ends)
        ):
            labels.extend(ends)
        elif len(span) == 1:
            groups[wire] = span
        else:
            long.append((wire, span, ends))
    # 让跨列数据线经过外侧回线槽。过多长线会遮挡图面，余下的以成对标号表达。
    bridges = {}
    lanes = [0, 0]

    def priority(item):
        _, span, ends = item
        # 优先保留宽数据通路，再考虑扇出和长度。
        source = next(p for p in ends if p["dir"] == "out")
        return (
            signal_kind(source) != "bus",
            -(source["width"] or 1),
            -len(ends),
            max(span) - min(span),
        )

    for wire, span, ends in sorted(long, key=priority):
        if len(bridges) >= max(4, min(16, len(columns) * 2)):
            labels.extend(ends)
            continue
        groups[wire] = span
        cy = mean(blocks[owner[p["id"]]].anchor(p)[1] for p in ends)
        bottom = int(cy > height / 2)
        lanes[bottom] += 1
        bridges[wire] = height + 20 * lanes[1] if bottom else -20 * lanes[0]

    tracks = defaultdict(list)
    for wire, span in groups.items():
        for gutter, ends in span.items():
            ys = [blocks[owner[p["id"]]].anchor(p)[1] for p in ends]
            if wire in bridges:
                ys.append(bridges[wire])
            start = next(
                (blocks[owner[p["id"]]].anchor(p)[1] for p in ends if side(p)), ys[0]
            )
            tracks[gutter].append((wire, min(ys), max(ys), start))
    badges = set()
    for p in labels:
        badges.add((blocks[owner[p["id"]]].col, side(p)))
    channels = {}
    x = 34
    for i in range(len(columns) + 1):
        x += 60 if (i - 1, 1) in badges else 0
        occupied = []
        # 相同通道可供纵向区间不相交的线网复用。下行路径按源端口从下往上布线。
        for wire, lo, hi, start in sorted(
            tracks[i], key=lambda t: (t[3] != t[2], -t[3] if t[3] != t[2] else t[3])
        ):
            slot = next(
                (
                    j
                    for j, runs in enumerate(occupied)
                    if all(b + 8 < lo or hi + 8 < a for a, b in runs)
                ),
                len(occupied),
            )
            if slot == len(occupied):
                occupied.append([])
            occupied[slot].append((lo, hi))
            channels[i, wire] = x + 28 + slot * 14
        x += 56 + max(0, len(occupied) - 1) * 14 if occupied else 12
        x += 60 if (i, 0) in badges else 0
        if i < len(columns):
            width = max(b.width for b in columns[i])
            for b in columns[i]:
                b.x = x
                b.width = width
            x += width
    shift = 20 * lanes[0] + 28
    for b in blocks.values():
        b.y += shift
    routes = {}
    for wire, span in groups.items():
        tree = defaultdict(list)

        def link(a, b):
            if a != b:
                tree[a].append(b)
                tree[b].append(a)

        last = None
        for i, ends in sorted(span.items()):
            track = channels[i, wire]
            points = set()
            for p in ends:
                a = blocks[owner[p["id"]]].anchor(p)
                tap = (track, a[1])
                points.add(tap)
                link(a, tap)
            if wire in bridges:
                top = (track, bridges[wire] + shift)
                points.add(top)
                if last is not None:
                    link(last, top)
                last = top
            order = sorted(points)
            for a, b in zip(order, order[1:]):
                link(a, b)
        routes[wire] = tree
    return dict(
        blocks=blocks,
        routes=routes,
        labels={p["id"] for p in labels},
        width=x + 34,
        height=height + shift + 20 * lanes[1] + 28,
    )
