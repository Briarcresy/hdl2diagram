"""核对架构视图中的资源共享与主路径，不规定图形布局。"""

from ..ir.architecture import required_text, text_list, validate_schema


def validate(view, request, sources):
    blocks, links = validate_schema(view, request, sources)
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
