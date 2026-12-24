from collections import Counter, defaultdict
from math import ceil
from .design import build_view
from ..ir.design import inventory, resolve


def partition(view, size):
    """从尚未放置的第一项出发，优先将相邻且扇出较小的网络放在同一页。"""
    nodes = view["nodes"]
    if len(nodes) <= size:
        return [nodes]
    owner = {p["id"]: n["id"] for n in nodes for p in n["pins"]}
    neighbors = defaultdict(Counter)
    for net in view["nets"]:
        if len(net["pins"]) > 8:
            continue
        group = list(dict.fromkeys(owner[k] for k in net["pins"]))
        for k in group:
            neighbors[k].update(group)
    todo = {n["id"]: n for n in nodes}
    groups = []
    while todo:
        group = []
        weights = Counter()
        # 均分剩余页面，避免最后一页只剩一个孤立模块。
        target = ceil(len(todo) / ceil(len(todo) / size))
        while todo and len(group) < target:
            key = max(weights, key=weights.get) if weights else next(iter(todo))
            group.append(todo.pop(key))
            weights.update({k: w for k, w in neighbors[key].items() if k in todo})
            weights.pop(key, None)
        groups.append(group)
    return groups


def pages_for(view, start, size):
    groups = partition(view, size)
    at = {p["id"]: i for i, g in enumerate(groups, start) for n in g for p in n["pins"]}
    by_page = defaultdict(list)
    for net in view["nets"]:
        ports = defaultdict(list)
        for k in net["pins"]:
            ports[at[k]].append(k)
        for i, local in ports.items():
            by_page[i].append(dict(net, pins=local, peers=sorted(ports.keys() - {i})))
    for i, g in enumerate(groups, start):
        yield dict(view, nodes=g, nets=by_page[i], page=i)


def build_book(raw, scope=None, recursive=False, size=32):
    if size < 1:
        raise ValueError("每页图元数量必须为正")
    scope = scope or raw.get("top_module")
    first = {}
    pages = []
    stack = [(scope, ())]
    while stack:
        path, parents = stack.pop()
        key = resolve(raw, path)
        if path in first or key in parents:
            raise ValueError(f"实例路径重复或层次递归：{path}")
        first[path] = len(pages) + 1
        view = build_view(raw, path)
        inventory(raw, view)
        pages.extend(pages_for(view, len(pages) + 1, size))
        if recursive:
            for inst in reversed(raw["modules"][key]["instances"]):
                sub = raw["modules"].get(inst["module_type"], {})
                if sub.get("kind") == "MODULE":
                    stack.append((path + "." + inst["instance_name"], parents + (key,)))
    for v in pages:
        v["pages"] = len(pages)
        for n in v["nodes"]:
            if n["kind"] == "instance":
                n["child_page"] = first.get(v["scope"] + "." + n["name"])
    return pages
