"""核对展示图的跨 Agent 交接。检查证据位置与图元覆盖，不推断 RTL 语义。"""

import re
import xml.etree.ElementTree as ET


def required_text(record, key):
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} 应为非空文本")
    return value


def text_list(record, key):
    values = record.get(key)
    if not isinstance(values, list) or not all(
        isinstance(v, str) and v.strip() for v in values
    ):
        raise ValueError(f"{key} 应为非空文本组成的列表，可用 [] 表示没有")
    return values


def evidence(item, sources):
    name = item.get("id", "语义审查")
    refs = text_list(item, "rtl")
    if not refs:
        raise ValueError(f"{name} 缺少 RTL 依据")
    for ref in refs:
        # 只查协调者提供的文件清单，绝不按工作 Agent 填写的路径打开文件。
        match = re.fullmatch(r"(.+):(\d+)(?:-(\d+))?", ref)
        if not match or match[1] not in sources:
            raise ValueError(f"{name} 的源码位置无效：{ref}")
        start, end = int(match[2]), int(match[3] or match[2])
        if not 1 <= start <= end <= sources[match[1]]:
            raise ValueError(f"{name} 的行号超出源码范围：{ref}")


def validate(view, request, sources):
    """检查需要画出的概念、连接及一条主路径，允许单块视图与反馈环。"""
    if view.get("version") != "architecture/1":
        raise ValueError("需要 architecture/1 版 Architecture IR")
    for key in ("job", "scope"):
        if view.get(key) != request[key]:
            raise ValueError(f"Architecture IR 的 {key} 与任务不符")
    required_text(view, "focus")
    for key in ("normal", "corner"):
        required_text(view["checks"], key)
    text_list(view, "unknowns")
    ids = set()
    blocks, links = {}, {}
    for key, index in (("blocks", blocks), ("links", links)):
        if not isinstance(view.get(key), list):
            raise ValueError(f"{key} 应为数组")
        for item in view[key]:
            name = required_text(item, "id")
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", name) or name in ids:
                raise ValueError(f"图元 ID 无效或重复：{name}")
            ids.add(name)
            required_text(item, "label")
            evidence(item, sources)
            index[name] = item
    if not blocks:
        raise ValueError("至少需要一个架构单元")
    for name, block in blocks.items():
        count = block.get("count", 1)
        if type(count) is not int or count < 1:
            raise ValueError(f"{name} 的 count 应为正整数，数量未确认时省略该字段")
        if "shared_by" in block:
            users = text_list(block, "shared_by")
            if (
                not users
                or set(users) - (blocks.keys() - {name})
                or len(set(users)) != len(users)
            ):
                raise ValueError(f"{name} 的 shared_by 应引用其他单元且不重复")
    for name, link in links.items():
        for end in ("from", "to"):
            if required_text(link, end) not in blocks:
                raise ValueError(f"{name} 的 {end} 引用了不存在的单元")
    path = text_list(view, "main_path")
    if not path and links:
        raise ValueError("含连线的架构应标明 main_path")
    prev = None
    for name in path:
        if name not in links or (prev is not None and links[name]["from"] != prev):
            raise ValueError(f"主路径在 {name} 处缺失或方向不连续")
        prev = links[name]["to"]


# 只检查可绘制图元和非空组，精确可见性仍以实际渲染为准。
NON_RENDERED = frozenset(
    "defs marker symbol metadata title desc style clipPath mask pattern".split()
)
WIRE = frozenset("path line polyline polygon use".split())
SHAPE = WIRE | {"rect", "circle", "ellipse", "text"}


def check_coverage(view, svg):
    """图面以 id 对应主要概念，坐标、造型、配色以及附加细节均由绘图者选择。"""
    objects = {}

    def visit(el):
        tag = el.tag.rsplit("}", 1)[-1]
        if (
            tag in NON_RENDERED
            or el.get("display") == "none"
            or el.get("visibility") == "hidden"
            or re.search(
                r"(?:^|;)\s*(?:display\s*:\s*none|visibility\s*:\s*hidden)\b",
                el.get("style", ""),
                re.I,
            )
        ):
            return set()
        shapes = {tag} if tag in SHAPE else set()
        for child in el:
            shapes.update(visit(child))
        if shapes and el.get("id") and (tag in SHAPE or tag == "g"):
            objects[el.get("id")] = (el, shapes)
        return shapes

    visit(ET.parse(svg).getroot())
    missing = [
        item["id"]
        for item in view["blocks"] + view["links"]
        if item["id"] not in objects
    ]
    if missing:
        raise ValueError("SVG 缺少架构图元 ID：" + "、".join(missing))
    blocks = {item["id"] for item in view["blocks"]}
    for link in view["links"]:
        obj, shapes = objects[link["id"]]
        if not shapes & WIRE:
            raise ValueError(f"{link['id']} 应对应连线或线组")
        # 可选的 data-from/to 也允许指向更细的端口。只比较已知的概念端点。
        for end in ("from", "to"):
            actual = obj.get("data-" + end)
            if actual in blocks and actual != link[end]:
                raise ValueError(f"{link['id']} 的 {end} 与架构视图不符")
