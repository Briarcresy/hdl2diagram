import re
import xml.etree.ElementTree as ET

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
