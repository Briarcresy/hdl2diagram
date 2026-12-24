#!/usr/bin/env python3
"""按实例路径展开工程图，按页交付 SVG、跨页查线索引及核对结果。"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import tempfile

from ..validation.design import check
from ..common.io import create_file, read_json
from ..visualization.schematic import render
from ..organization.pagination import build_book as build_book


def filename(page):
    return f"page-{page:03d}.design.svg"


def ref(page):
    return f"[第 {page} 页]({filename(page)})"


def code(value):
    return "`" + value.replace("`", "&#96;").replace("|", "&#124;") + "`"


def index(pages):
    headers = [
        "# RTL 设计图目录",
        "",
        "按实例路径打开图纸。蓝色实例框中的 p. 指向内部详图首页。相同 W 编号只在同一作用域内关联。",
        "",
        "| 图纸 | 实例路径 | 模块类型 | 直接子实例 |",
        "|---|---|---|---|",
    ]
    nets = defaultdict(list)
    for v in pages:
        children = []
        for n in v["nodes"]:
            if n["kind"] == "instance":
                title = code(n["name"])
                if n["child_page"]:
                    title += f"（{ref(n['child_page'])}）"
                children.append(title)
        link = ref(v["page"])
        headers.append(
            f"| {link} | {code(v['scope'])} | {code(v['module'])} | {'、'.join(children) or '—'} |"
        )
        shared = {w["id"]: w["name"] for w in v["nets"] if w["peers"]}
        for n in v["nodes"]:
            for p in n["pins"]:
                if p["net"] not in shared:
                    continue
                key = (v["scope"], p["net"].upper(), shared[p["net"]])
                obj = (
                    n["name"] if n["kind"] != "logic" else n["name"] + "@" + n["source"]
                )
                nets[key].append(link + " " + code(obj + "." + p["name"]))
    pending = defaultdict(list)
    for v in pages:
        for issue in v["issues"]:
            pending[v["scope"], issue].append(ref(v["page"]))
    if pending:
        headers.extend(["", "## 待核实的 RTL", ""])
        for (scope, issue), links in pending.items():
            headers.append(f"- {code(scope)}（{'、'.join(links)}） {code(issue)}")
    if nets:
        headers.extend(
            [
                "",
                "## 跨页网络",
                "",
                "| 作用域 | 标号 | 网络 | 图纸与端口 |",
                "|---|---|---|---|",
            ]
        )
        for (scope, w, name), ports in nets.items():
            headers.append(
                f"| {code(scope)} | {w} | {code(name)} | {'、'.join(ports)} |"
            )
    return "\n".join(headers) + "\n"


def inspect_book(pages, directory, bbox=True):
    expected = {filename(v["page"]) for v in pages}
    actual = {f.name for f in directory.glob("*.svg")}
    if actual != expected:
        raise ValueError("图纸缺失或多出：" + "、".join(sorted(expected ^ actual)))
    if (directory / "index.md").read_text(encoding="utf-8") != index(pages):
        raise ValueError("图纸目录或跨页端口映射与硬件事实不符")
    results = []
    for v in pages:
        result = check(v, directory / filename(v["page"]), bbox)
        if result["status"] != "verified":
            results.append(dict(result, page=v["page"]))
    status = (
        "failed"
        if any(r["errors"] for r in results)
        else "partial"
        if results
        else "verified"
    )
    return dict(
        status=status,
        pages=len(pages),
        scopes=len({v["scope"] for v in pages}),
        verified=len(pages) - len(results),
        diagnostics=results,
    )


def publish(pages, directory, bbox=True, lang="en"):
    if directory.exists():
        raise FileExistsError(f"请另选尚不存在的目录：{directory}")
    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory.parent) as tmp:
        stage = Path(tmp) / "book"
        stage.mkdir()
        for v in pages:
            (stage / filename(v["page"])).write_text(
                render(v, lang=lang), encoding="utf-8"
            )
        (stage / "index.md").write_text(index(pages), encoding="utf-8")
        report = inspect_book(pages, stage, bbox)
        if report["status"] != "failed":
            stage.rename(directory)
    return report


def main(argv=None, *, prog=None, stage):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    if stage == "visualization":
        parser.add_argument("--view", type=Path, required=True, help="已核实的分页视图")
    else:
        parser.add_argument("--ir", type=Path, required=True)
        parser.add_argument("--scope", help="完整实例路径，默认顶层")
        parser.add_argument(
            "--recursive", action="store_true", help="逐实例展开全部子层"
        )
        parser.add_argument("--page-size", type=int, default=32, help="每页图元上限")
    if stage == "organization":
        parser.add_argument(
            "--save-view", type=Path, required=True, help="写入分页视图"
        )
    elif stage == "validation":
        parser.add_argument(
            "--check", type=Path, required=True, help="只读核对已有目录"
        )
    else:
        parser.add_argument("--lang", choices=("en", "zh"), default="en")
        parser.add_argument(
            "-o", "--output", type=Path, required=True, help="新建图册目录"
        )
    if stage != "organization":
        parser.add_argument("--skip-bbox", action="store_true")
        parser.add_argument("--strict", action="store_true")
    parser.set_defaults(strict=False)
    args = parser.parse_args(argv)
    try:
        if stage == "visualization":
            pages = read_json(args.view)
            if not isinstance(pages, list) or not pages:
                raise ValueError("请提供非空分页视图")
        else:
            pages = build_book(
                read_json(args.ir),
                args.scope,
                args.recursive,
                args.page_size,
            )
        if stage == "organization":
            create_file(args.save_view, json.dumps(pages, ensure_ascii=False, indent=2))
            report = dict(status="organized", pages=len(pages))
        elif stage == "validation":
            report = inspect_book(pages, args.check, not args.skip_bbox)
        else:
            report = publish(pages, args.output, not args.skip_bbox, lang=args.lang)
    except (ValueError, KeyError, OSError, AttributeError, TypeError) as exc:
        report = dict(status="failed", errors=[str(exc)])
    print(json.dumps(report, ensure_ascii=False))
    return int(
        report["status"] == "failed" or (args.strict and report["status"] != "verified")
    )
