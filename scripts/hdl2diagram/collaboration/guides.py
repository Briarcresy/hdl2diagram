"""为派工包与命令行提供同一份阅读清单。"""

import argparse
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3] / "references"
TOPICS = {
    "team": "collaboration.md#team",
    "isolation": "collaboration.md#isolation",
    "assign": "collaboration.md#assign",
    "init": "collaboration.md#init",
    "analysis": "collaboration.md#analyst",
    "dispatch": "collaboration.md#dispatch",
    "finish": "collaboration.md#finish",
    "work": "collaboration.md#work",
    "depth": "collaboration.md#depth",
    "review": "collaboration.md#review",
    "frontends": "analysis/hdl_frontends.md#backends",
    "options": "analysis/hdl_frontends.md#options",
    "diagnostics": "analysis/hardware_ir.md#troubleshooting",
    "hardware": "analysis/hardware_ir.md#full",
    "query": "analysis/hardware_ir.md#query",
    "composition": "architecture/patterns.md#composition",
    "zoom": "architecture/patterns.md#zoom-plan",
    "drawing": "visualization/visual_style.md#drawing",
    "proof": "visualization/visual_style.md#review",
    "ports": "visualization/routing.md#ports",
    "symbol-use": "visualization/symbols.md#usage",
    "single": "analysis/hdl_frontends.md#single",
    "abstraction": "architecture/abstraction.md#scope",
    "trace": "architecture/abstraction.md#trace",
    "choices": "architecture/abstraction.md#choices",
    "generators": "architecture/abstraction.md#generators",
    "architecture": "architecture/architecture_ir.md",
    "ids": "architecture/architecture_ir.md#ids",
    "patterns": "architecture/patterns.md",
    "routing": "visualization/routing.md",
    "symbols": "visualization/symbols.md",
    "examples": "visualization/examples.md",
    "color": "visualization/visual_style.md#color",
    "hierarchy": "visualization/visual_style.md#hierarchy",
    "type": "visualization/visual_style.md#type",
    "geometry": "visualization/visual_style.md#geometry",
    "density": "visualization/visual_style.md#density",
    "proofing": "visualization/visual_style.md#proofing",
    "delivery": "environment.md#delivery",
}
# 阶段名沿用返工协议中的 analysis、view、drawing、review。
ROLES = {
    "coordinator": (
        "coordination",
        "team isolation assign init dispatch finish",
        "review delivery",
    ),
    "analysis": (
        "analysis",
        "analysis frontends",
        "options diagnostics hardware query generators",
    ),
    "architecture": (
        "view",
        "work abstraction trace choices architecture",
        "depth generators query patterns",
    ),
    "illustration": (
        "drawing",
        "work examples ids composition zoom drawing hierarchy type density ports symbol-use",
        "depth patterns color routing symbols geometry proof proofing delivery",
    ),
    "semantic": ("review", "work review trace choices", "query hardware abstraction"),
    "visual": (
        "review",
        "work review hierarchy density ports proofing",
        "type geometry routing symbols",
    ),
}


def reading(role, solo=False):
    stage, first, extra = ROLES[role]
    first, extra = first.split(), extra.split()
    if solo:
        # 独立制作沿用相同技术指南，仅替换协作和交接要求。
        first = [
            k for k in first if k not in {"analysis", "work", "architecture", "ids"}
        ]
        extra = [k for k in extra if k != "depth"]
        if role == "analysis":
            first.append("single")
        elif role == "illustration":
            first.append("proof")
            extra.remove("proof")
    return dict(
        stage=stage,
        read_first=[TOPICS[k] for k in first],
        read_on_demand={k: TOPICS[k] for k in extra},
    )


def section(ref):
    name, _, anchor = ref.partition("#")
    body = (ROOT / name).read_text(encoding="utf-8")
    if not anchor:
        return body.strip()
    _, found, rest = body.partition(f'<a id="{anchor}"></a>')
    lines = rest.strip().splitlines()
    if not found or not lines or not lines[0].startswith("#"):
        raise ValueError(f"无效章节：{ref}")
    depth = len(lines[0].split()[0])
    fenced = False
    for i, line in enumerate(lines[1:], 1):
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and re.match(r"^#{1,%d} " % depth, line):
            if lines[i - 1].startswith("<a id="):
                i -= 1
            return "\n".join(lines[:i]).strip()
    return "\n".join(lines).strip()


def main(argv=None, *, prog=None):
    parser = argparse.ArgumentParser(prog=prog, description=__doc__)
    parser.add_argument("--role", choices=ROLES)
    parser.add_argument("--solo", action="store_true", help="独立制作时省略派工协议")
    parser.add_argument(
        "--topic", choices=TOPICS, action="append", help="指定时仅显示所选专题，可重复"
    )
    args = parser.parse_args(argv)
    if not args.role and not args.topic:
        parser.error("请指定 --role 或 --topic")
    if args.solo and args.role not in ("analysis", "architecture", "illustration"):
        parser.error("--solo 用于 analysis、architecture 或 illustration")
    plan = reading(args.role, args.solo) if args.role else None
    refs = [TOPICS[k] for k in args.topic] if args.topic else plan["read_first"]
    for ref in dict.fromkeys(refs):
        print(f"【references/{ref}】\n{section(ref)}\n")
    if plan and not args.topic:
        print("按需查阅（--topic）：" + "、".join(plan["read_on_demand"]))
