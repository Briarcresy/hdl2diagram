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
    "commands": "collaboration.md#commands",
    "depth": "collaboration.md#depth",
    "review": "collaboration.md#review",
    "frontends": "analysis/hdl_frontends.md#backends",
    "options": "analysis/hdl_frontends.md#options",
    "diagnostics": "analysis/hardware_ir.md#troubleshooting",
    "hardware": "analysis/hardware_ir.md#full",
    "query": "analysis/hardware_ir.md#query",
    "structure": "design_mode.md#single",
    "book": "design_mode.md#book",
    "inspect": "design_mode.md#inspect",
    "verification": "design_mode.md#verification",
    "rules": "presentation_mode.md#presentation-rules",
    "composition": "presentation_mode.md#composition",
    "drawing": "presentation_mode.md#drawing",
    "proof": "presentation_mode.md#review",
    "abstraction": "organization/abstraction.md#scope",
    "trace": "organization/abstraction.md#trace",
    "choices": "organization/abstraction.md#choices",
    "generators": "organization/abstraction.md#generators",
    "architecture": "organization/architecture_ir.md",
    "ids": "organization/architecture_ir.md#ids",
    "patterns": "organization/patterns.md",
    "routing": "visualization/routing.md",
    "symbols": "visualization/symbols.md",
    "examples": "visualization/examples.md",
    "color": "visualization/visual_style.md#color",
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
    "structure": (
        "view",
        "work commands",
        "structure book hardware query verification",
    ),
    "architecture": (
        "view",
        "work abstraction architecture",
        "depth trace choices generators query patterns",
    ),
    "schematic": ("drawing", "work commands inspect", "book verification delivery"),
    "illustration": (
        "drawing",
        "work rules ids drawing type density",
        "depth composition patterns color routing symbols examples geometry proofing delivery",
    ),
    "semantic": ("review", "work review", "query hardware"),
    "visual": ("review", "work review proofing", "type geometry"),
}


def reading(role, mode=None):
    stage, first, extra = ROLES[role]
    if role in ("visual", "semantic"):
        if mode == "design":
            extra += " inspect verification book"
        elif mode == "presentation":
            extra += " rules proof " + (
                "abstraction trace" if role == "semantic" else "density routing"
            )
    return dict(
        stage=stage,
        read_first=[TOPICS[k] for k in first.split()],
        read_on_demand={k: TOPICS[k] for k in extra.split()},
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
    parser.add_argument("--mode", choices=("design", "presentation"))
    parser.add_argument(
        "--topic", choices=TOPICS, action="append", help="指定时仅显示所选专题，可重复"
    )
    args = parser.parse_args(argv)
    if not args.role and not args.topic:
        parser.error("请指定 --role 或 --topic")
    plan = reading(args.role, args.mode) if args.role else None
    refs = [TOPICS[k] for k in args.topic] if args.topic else plan["read_first"]
    for ref in dict.fromkeys(refs):
        print(f"【references/{ref}】\n{section(ref)}\n")
    if plan and not args.topic:
        print("按需查阅（--topic）：" + "、".join(plan["read_on_demand"]))
