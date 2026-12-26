"""在已展开的 Hardware IR 中定位实例。"""


def resolve(raw, scope):
    """逐层沿实际例化关系解析路径，不能用原始类型代替特化后的定义。"""
    if raw.get("schema_version") != "2.1":
        raise ValueError(
            "实例路径查询需要 2.1 版完整 IR，请用同版解析器重新解析，勿使用 --brief"
        )
    path = key = raw["top_module"]
    scope = scope or path
    while scope != path:
        children = {
            path + "." + inst["instance_name"]: inst["module_type"]
            for inst in raw["modules"][key]["instances"]
        }
        matches = [k for k in children if k == scope or scope.startswith(k + ".")]
        if len(matches) != 1:
            raise ValueError(f"实例路径 {scope} 无法从 {path} 唯一定位，请从顶层名开始")
        path = matches[0]
        key = children[path]
    if raw["modules"][key]["kind"] != "MODULE":
        raise ValueError(f"{scope} 不是模块实例")
    return key
