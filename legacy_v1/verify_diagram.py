#!/usr/bin/env python3
"""复用解析器的结构摘要，核验事实层、标注、边归属和可见图元。"""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

from parse_verilog import compute_canonical_digest


def members(row, key):
    ids = row[key]
    if not isinstance(ids, list) or not ids or not all(isinstance(i, str) and i for i in ids):
        raise ValueError(f"{key} 必须是非空字符串列表")
    return ids


def check_edges(raw, mapping, annotations, errors):
    scopes = raw["scopes"]
    selected = mapping["scopes"]
    if not isinstance(selected, (list, dict)) or not selected:
        raise ValueError("映射必须至少指定一个作用域")
    index = {edge["id"]: (scope, edge) for scope, obj in scopes.items() for edge in obj["edges"]}
    top = raw["top_module"]
    if top not in selected or len(set(selected)) != len(selected):
        errors.append("旁表遗漏顶层或重复列出作用域")
    if annotations:
        instances = {i["instance_name"]: i["module_type"] for i in raw["modules"][top]["instances"]}
        expanded = {instances[name] for name in annotations.get("expand_modules", [])}
        if set(selected) != {top} | expanded:
            errors.append("旁表作用域与标注展开列表不一致")
    if len(index) != sum(len(s["edges"]) for s in scopes.values()):
        errors.append("原始边编号重复")
    expected_nodes = Counter(
        (scope, i["instance_name"], i["module_type"])
        for scope in selected
        if scope in scopes
        for i in raw["modules"][scope]["instances"]
    )
    actual_nodes = Counter()
    for node in mapping["nodes"]:
        if node["kind"] == "instance":
            actual_nodes[node["scope"], node["instance"], node["module"]] += 1
        elif (
            node["kind"] != "boundary"
            or node["scope"] not in selected
            or not (node["scope"] == node["module"] == node["instance"])
        ):
            errors.append(f"非法边界节点 {node['svg_id']}")
    if actual_nodes != expected_nodes:
        errors.append("旁表实例集合与原始作用域不一致")
    expected = set()
    for scope in selected:
        if scope not in scopes:
            errors.append(f"映射中有未知作用域 {scope}")
        else:
            expected.update(edge["id"] for edge in scopes[scope]["edges"])

    for source, keys, field in [
        (annotations, ("bus_groups", "global_signals"), "edge_ids"),
        (mapping, ("edges", "hidden_globals"), "raw_edge_ids"),
    ]:
        counts = Counter()
        for key in keys:
            for row in source.get(key, []):
                ids = members(row, field)
                counts.update(ids)
                pairs = set()
                for eid in ids:
                    if eid not in index or (source is mapping and eid not in expected):
                        errors.append(f"{key} 引用了虚构或未展示的边 {eid}")
                        continue
                    scope, edge = index[eid]
                    if row.get("scope", scope) != scope:
                        errors.append(f"{key} 中 {eid} 的作用域不匹配")
                    if key in ("global_signals", "hidden_globals"):
                        if row["net"] != edge["net"]:
                            errors.append(f"{eid} 与隐藏信号名不符")
                    else:
                        pairs.add(
                            (scope, edge["direction"], edge["from"]["instance"], edge["to"]["instance"])
                        )
                if len(pairs) > 1:
                    errors.append(f"{key} 中方向或起止实例不一致，不能折叠 {ids}")
        for eid, count in counts.items():
            if count > 1:
                errors.append(f"{field} 重复引用 {eid} 共 {count} 次")
        if source is mapping:
            for eid in sorted(expected - counts.keys()):
                errors.append(f"映射遗漏原始边 {eid}")

    # 校验每条绘制记录的实际端点，并对照标注授权的边集合逐组核算。
    for item in mapping["edges"]:
        for eid in item["raw_edge_ids"]:
            if eid in index:
                _, edge = index[eid]
                if any(item[key + "_instance"] != edge[key]["instance"] for key in ("from", "to")):
                    errors.append(f"{eid} 的旁表端点与原始连接不一致")
    for row in mapping.get("hidden_globals", []):
        loads = {
            (index[e][1]["to"]["instance"], index[e][1]["to"]["port"])
            for e in row["raw_edge_ids"]
            if e in index
        }
        if row["fanout"] != len(loads):
            errors.append(f"{row['net']} 的隐藏负载数错误")
    if annotations:
        for field, target in (("bus_groups", "edges"), ("global_signals", "hidden_globals")):
            declared = Counter(
                frozenset(row["edge_ids"]) for row in annotations.get(field, []) if row["scope"] in selected
            )
            actual = Counter(
                frozenset(row["raw_edge_ids"])
                for row in mapping.get(target, [])
                if target == "hidden_globals" or row["kind"] == "bus_group"
            )
            if declared != actual:
                errors.append(f"旁表与标注中的 {field} 归属不一致")
    for row in mapping["edges"]:
        if row["kind"] not in ("direct", "bus_group") or (
            row["kind"] == "direct" and len(row["raw_edge_ids"]) != 1
        ):
            errors.append(f"旁表边类型与成员数量不一致 {row['svg_id']}")
    grouped = set()
    for group in annotations.get("groups", []):
        for name in members(group, "members"):
            member = (group["scope"], name)
            if name == group["scope"] or name not in scopes[group["scope"]]["nodes"]:
                errors.append(f"未知分组实例 {member}")
            if member in grouped:
                errors.append(f"分组成员重复 {member}")
            grouped.add(member)


def check_svg(root, mapping, errors):
    ns = "{http://www.w3.org/2000/svg}" if root.tag.startswith("{") else ""
    if root.tag != ns + "svg":
        raise ValueError("根元素必须是 SVG")
    ids = Counter()
    visible_groups = set()
    labels = []

    drawn_edges = set()

    def visit(elem, hidden=False, legend=False, edge_id=None):
        """沿树传递隐藏状态，向上汇总可见图元。"""
        tag = elem.tag.removeprefix(ns)
        ident = elem.get("id")
        legend = legend or ident == "legend"
        if ident and ident.startswith("edge__"):
            edge_id = ident
        if ident:
            ids[ident] += 1
        style = dict(part.strip().split(":", 1) for part in elem.get("style", "").split(";") if ":" in part)
        attrs = {**elem.attrib, **{k.strip(): v.strip() for k, v in style.items()}}
        hidden = (
            hidden
            or tag in ("defs", "clipPath", "mask", "symbol", "pattern", "marker")
            or attrs.get("display") == "none"
            or attrs.get("visibility") in ("hidden", "collapse")
            or re.fullmatch(r"0*\.?0+%?", attrs.get("opacity", "1"))
        )
        visible = not hidden and tag in ("path", "polygon", "ellipse", "rect")
        if tag == "text" and not hidden:
            label = "".join(elem.itertext()).strip()
            if label:
                if not label.isascii():
                    errors.append("图面含有非英文字符")
                if legend:
                    labels.append(label)
                visible = True
        if (
            not hidden
            and tag == "path"
            and edge_id
            and attrs.get("d")
            and attrs.get("class") != "crossing-gap"
            and attrs.get("stroke") != "none"
        ):
            drawn_edges.add(edge_id)
        for child in elem:
            visible |= visit(child, hidden, legend, edge_id)
        if tag == "g" and visible and ident:
            visible_groups.add(ident)
        return visible

    visit(root)
    registered = set()
    for key in ("nodes", "edges"):
        for item in mapping[key]:
            ident = item["svg_id"]
            if key == "edges" and ident not in drawn_edges:
                errors.append(f"SVG 中 {ident} 缺少可见连线")
            if ident in registered:
                errors.append(f"映射重复登记 {ident}")
            registered.add(ident)
            if ids[ident] != 1 or ident not in visible_groups:
                errors.append(f"SVG 中 {ident} 缺失、重复或组内没有可见图元")
    for ident in sorted(ids.keys() - registered):
        if ident.startswith(("node__", "edge__")):
            errors.append(f"SVG 中有未登记的业务图元 {ident}")
    for row in mapping.get("hidden_globals", []):
        net = row["net"]
        token = f"{row['scope']}.{net} ({row['fanout']})"
        if not any(re.search(r"(?<![A-Za-z0-9_$])" + re.escape(token), label) for label in labels):
            errors.append(f"SVG 图例缺少全局信号 {net}")


class Parser(argparse.ArgumentParser):
    def format_usage(self):
        return super().format_usage().replace("usage:", "用法：", 1)

    def format_help(self):
        return super().format_help().replace("usage:", "用法：", 1)

    def error(self, message):
        self.exit(1, "参数错误，请用 --help 查看必填参数和用法。\n")


def main():
    parser = Parser(
        description=__doc__,
        add_help=False,
        usage="%(prog)s --raw 文件 --svg 文件 --map 文件 [--annotations 文件]",
    )
    options = parser.add_argument_group("参数")
    options.add_argument("-h", "--help", action="help", help="显示帮助并退出")
    for key, desc in [
        ("raw", "原始事实层"),
        ("svg", "架构图"),
        ("map", "图元映射"),
        ("annotations", "可选标注层"),
    ]:
        options.add_argument(
            "--" + key, required=key != "annotations", type=Path, metavar="文件", help=desc
        )
    args = parser.parse_args()
    errors = []
    try:
        raw, mapping, annotations = documents = [
            json.loads(path.read_text(encoding="utf-8")) if path else {}
            for path in (args.raw, args.map, args.annotations)
        ]
        digest = compute_canonical_digest(raw)
        for path, doc in zip((args.raw, args.map, args.annotations), documents):
            if path and doc.get("raw_digest") != digest:
                errors.append(f"{path} 的原始摘要不匹配")
        check_edges(raw, mapping, annotations, errors)
        check_svg(ET.parse(args.svg).getroot(), mapping, errors)
    except OSError as exc:
        errors.append(f"无法读取文件 {exc.filename}（错误码 {exc.errno}）")
    except ET.ParseError as exc:
        errors.append(f"SVG 格式错误，行列位置 {exc.position}")
    except json.JSONDecodeError as exc:
        errors.append(f"JSON 格式错误，第 {exc.lineno} 行第 {exc.colno} 列")
    except KeyError as exc:
        errors.append(f"缺少必要字段 {exc}")
    except (TypeError, AttributeError, UnicodeError, LookupError, RecursionError):
        errors.append("输入结构、编码或字段类型错误")
    except ValueError as exc:
        errors.append(str(exc))
    for error in errors:
        print(f"错误：{error}", file=sys.stderr)
    if not errors:
        print("架构图校验通过。")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
