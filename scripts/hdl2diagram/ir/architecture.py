"""核对 Architecture IR 的字段、标识符及源码证据位置。"""

import re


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


def validate_schema(view, request, sources):
    """检查交接字段并按 ID 建立单元和连线索引。"""
    if view.get("version") != "architecture/1":
        raise ValueError("需要 architecture/1 版 Architecture IR")
    if view.get("job") != request["job"]:
        raise ValueError("Architecture IR 的 job 与任务不符")
    scope = required_text(view, "scope")
    if request["scope"] is not None and scope != request["scope"]:
        raise ValueError("Architecture IR 的 scope 与任务不符")
    if request["scope"] is None and "." in scope:
        raise ValueError("默认绘制顶层，子层级请在初始化时指定 --scope")
    if request["config"] is None:
        required_text(view, "config")
    elif "config" in view and view["config"] != request["config"]:
        raise ValueError("配置与任务不符，变更配置须重新初始化")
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
    return blocks, links
