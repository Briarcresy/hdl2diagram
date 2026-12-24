"""按实例路径查看已解析的 Hardware IR，限制返回的记录数。"""

import argparse
import json
from itertools import islice
from pathlib import Path
from ..common.io import read_json
from .design import resolve


def instances(modules, key, path, target):
    stack = [(key, path, ())]
    while stack:
        key, path, parents = stack.pop()
        if key in parents:
            raise ValueError(f"实例层次递归：{path}")
        children = []
        for item in modules[key]["instances"]:
            child = item["module_type"]
            name = path + "." + item["instance_name"]
            original = item.get("orig_module_type", child)
            if target in (child, original):
                yield dict(path=name, module_type=child, orig_module_type=original)
            if modules.get(child, {}).get("kind") == "MODULE":
                children.append((child, name, parents + (key,)))
        stack.extend(reversed(children))


def query(
    raw,
    *,
    scope=None,
    connections=None,
    trace=None,
    target=None,
    summary=False,
    limit=20,
    offset=0,
):
    if not 1 <= limit <= 200 or offset < 0:
        raise ValueError("limit 应在 1 到 200 之间，offset 不能为负")
    if connections and scope and connections != scope:
        raise ValueError("连接查询只能指定一个作用域")
    top = raw["top_module"]
    path = connections or scope or top
    modules = raw["modules"]
    version = raw["schema_version"]
    result = dict(
        top=top,
        scope=path,
        version=version,
        definitions=len(modules),
        warnings=len(raw.get("parse_warnings", [])),
    )
    if version == "2.0":
        if path != top or connections or trace or target:
            raise ValueError("静态 IR 只支持顶层摘要，无法核实实例和连接")
        result["notice"] = "静态源码线索，未经展开"
        key = top
    else:
        key = resolve(raw, path)
    mod = modules[key]
    result.update(module=key, ports=len(mod["ports"]), children=len(mod["instances"]))
    if summary or version == "2.0":
        return result
    if target:
        rows = instances(modules, key, path, target)
    elif connections or trace:
        edges = raw["scopes"][key]["edges"]
        rows = (edge for edge in edges if trace is None or edge["net"] == trace)
        result["notice"] = (
            "仅列出当前作用域已解析的边，含简单别名。请结合诊断核实多驱动和缺失绑定。"
        )
    elif scope:
        rows = (
            dict(path=path + "." + i["instance_name"], module_type=i["module_type"])
            for i in mod["instances"]
        )
    else:
        return result
    items = list(islice(rows, offset, offset + limit + 1))
    result.update(
        items=items[:limit], next_offset=offset + limit if len(items) > limit else None
    )
    return result


def main(argv=None, *, prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument("ir", type=Path)
    parser.add_argument("--scope", help="限定实例路径，单独使用时列出直接子实例")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--summary", action="store_true", help="仅输出概要")
    group.add_argument("--instances", metavar="TYPE", help="按模块类型查找实例")
    group.add_argument("--connections", metavar="PATH", help="列出作用域内的连接")
    group.add_argument("--trace", metavar="NET", help="精确匹配当前作用域的线网名")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--offset", type=int, default=0)
    args = parser.parse_args(argv)
    try:
        result = query(
            read_json(args.ir),
            scope=args.scope,
            summary=args.summary,
            connections=args.connections,
            trace=args.trace,
            target=args.instances,
            limit=args.limit,
            offset=args.offset,
        )
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (KeyError, ValueError, TypeError, OSError, OverflowError) as exc:
        parser.error(f"无法查询完整 Hardware IR：{exc}")
