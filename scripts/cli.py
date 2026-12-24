#!/usr/bin/env python3
"""按阶段调用 hdl2diagram 工具，只加载本次命令的实现。"""

import argparse
from importlib import import_module
from pathlib import Path
import sys

COMMANDS = {
    "analysis": {
        "parse": ("analysis.cli", "按配置解析多种 HDL"),
        "verilog": ("analysis.cli", "使用 Verilator 解析 Verilog/SV"),
        "query": ("ir.query", "按实例路径和线网查询 Hardware IR"),
    },
    "organization": {
        "design": ("organization.design", "组织单层设计视图"),
        "book": ("collaboration.book", "从 Hardware IR 生成分页视图"),
    },
    "visualization": {
        "schematic": ("visualization.schematic", "从设计视图绘制工程图"),
        "book": ("collaboration.book", "从分页视图绘制图册"),
        "symbols": ("visualization.symbols", "提取 SVG 符号与锚点"),
        "export": ("visualization.export", "导出 PNG"),
    },
    "validation": {
        "design": ("validation.design", "核对工程图与 RTL 绑定"),
        "svg": ("validation.svg_check", "检查 SVG 样式与几何布局"),
        "book": ("collaboration.book", "核对已有图册"),
    },
    "collaboration": {
        "init": ("collaboration.workflow", "初始化任务"),
        "next": ("collaboration.workflow", "检查进度和返工要求"),
        "submit": ("collaboration.workflow", "回收角色产物"),
        "book": ("collaboration.book", "单 Agent 从 Hardware IR 直接生成图册"),
        "deliver": ("collaboration.delivery", "校验双语 SVG 并导出 PNG"),
    },
    "common": {
        "doctor": ("common.doctor", "检查本机依赖"),
        "guide": ("collaboration.guides", "按角色或专题查阅指南"),
    },
}


def main(argv=None):
    program = Path(sys.argv[0]).name
    args = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(prog=program, description=__doc__)
    parser.add_argument(
        "stage", choices=COMMANDS, help="选择阶段，追加 --help 查看子命令"
    )
    if not args or args[0] in ("-h", "--help"):
        parser.print_help()
        return 0
    stage = parser.parse_args(args[:1]).stage
    commands = COMMANDS[stage]
    parser = argparse.ArgumentParser(
        prog=f"{program} {stage}",
        description="\n".join(f"{key:12} {info[1]}" for key, info in commands.items()),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("command", choices=commands)
    command = parser.parse_args(args[1:2]).command
    name = commands[command][0]
    package = f"{__package__}.hdl2diagram" if __package__ else "hdl2diagram"
    module = import_module(f"{package}.{name}")
    # 协作流程自己解析 init、next 和 submit，复用原有的子命令校验。
    consumed = 1 if name == "collaboration.workflow" else 2
    options = {"prog": " ".join([program, *args[:consumed]])}
    if name == "analysis.cli":
        options["legacy"] = command == "verilog"
    elif name == "collaboration.book":
        options["stage"] = stage
    return module.main(args[consumed:], **options)


if __name__ == "__main__":
    raise SystemExit(main())
