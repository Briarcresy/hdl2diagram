from collections import Counter


def resolve(raw, scope):
    """逐层沿实际例化关系解析路径，不能用原始类型代替特化后的定义。"""
    if not raw.get("capabilities", {}).get("design", True):
        raise ValueError(
            "静态结果只能用于展示图。请提供已生成的 Verilog/SV 并使用 Verilator 或 pyslang 展开。"
        )
    if raw.get("schema_version") != "2.1":
        raise ValueError(
            "设计模式需要 2.1 版完整 IR，请用同版解析器重新解析，勿使用 --brief"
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


def inventory(raw, view):
    """按声明重新点数，逐项核对绑定。接口按形参计数，成员仍在图上逐个核对。"""
    key = resolve(raw, view["scope"])
    mod = raw["modules"][key]
    instances = {
        i["instance_name"]: i
        for i in mod["instances"]
        if raw["modules"].get(i["module_type"], {}).get("kind") != "IFACE"
    }
    actual = {n["name"]: n for n in view["nodes"] if n["kind"] == "instance"}
    drawn = [n["name"] for n in view["nodes"] if n["kind"] == "instance"]
    wanted = list(instances)
    if Counter(drawn) != Counter(wanted):
        raise ValueError(
            f"实例清单不符，缺少 {list((Counter(wanted) - Counter(drawn)).elements())}，多出 {list((Counter(drawn) - Counter(wanted)).elements())}"
        )
    nets = {w["id"]: w for w in view["nets"]}
    counts = Counter()
    for name, inst in instances.items():
        child = raw["modules"].get(inst["module_type"])
        node = actual[name]
        if node["type"] != inst["orig_module_type"]:
            raise ValueError(f"{name} 的模块类型不符")
        if not child:
            counts["unknown"] += len(node["pins"])
            continue
        bindings = {p["port"]: p for p in inst["pins"]}
        pins = {p["name"]: p for p in node["pins"]}
        for decl in child["ports"]:
            port = decl["name"]
            binding = bindings.get(port, {})
            kind = binding.get("kind", "unknown")
            label = "NC" if kind == "unconnected" else binding.get("raw_expr") or "?"
            p = pins.get(port)
            if not p or p["label"] != label or p["width"] != decl["width_bits"]:
                raise ValueError(f"{name}.{port} 的标签或位宽与声明不符")
            if kind == "net":
                wire = nets.get(p["net"])
                if not wire or wire["name"] != label or p["id"] not in wire["pins"]:
                    raise ValueError(f"{name}.{port} 的实际网络与绑定 {label} 不符")
            counts[{"unconnected": "nc", "unknown": "unknown"}.get(kind, "bound")] += 1
        for port, decl in child["interface_ports"].items():
            binding = bindings.get(port, {})
            role = decl["interface"]
            base = binding.get("raw_expr")
            if role["complete"] and base:
                for field in role["members"]:
                    pin = pins.get(port + "." + field)
                    if not pin or pin["label"] != base + "." + field:
                        raise ValueError(f"{name}.{port}.{field} 的接口成员绑定不符")
                counts["bound"] += 1
            else:
                counts["unknown"] += 1
    boundary = Counter(
        p["name"] for n in view["nodes"] if n["kind"] == "boundary" for p in n["pins"]
    )
    if any(boundary[p["name"]] != 1 for p in mod["ports"]):
        raise ValueError("模块边界与端口声明不符")
    return {
        "boundary_ports": len(mod["ports"]) + len(mod["interface_ports"]),
        "endpoints": dict(
            total=sum(counts.values()),
            bound=counts["bound"],
            nc=counts["nc"],
            unknown=counts["unknown"],
        ),
    }
