from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

from ..ir.hardware import brief, markdown
from .snapshot import require_inside
from .frontend import analyze
from .inputs import collect_files, expand_lists
from .verilator import build_ir_raw


def main(argv: list[str] | None = None, *, prog=None, legacy=False) -> int:
    class Parser(argparse.ArgumentParser):
        def format_help(self):
            return super().format_help().replace("usage:", "用法：", 1)

        def error(self, message):
            self.exit(2, f"参数无效：{message}。请使用 --help 查看用法。\n")

    parser = Parser(
        prog=prog,
        add_help=False,
        usage="%(prog)s [选项] 源码路径 ...",
        description="基于 verilator --json-only 解析 Verilog/SystemVerilog 并生成 ir_raw.json",
    )
    if not legacy:
        parser.description = "解析 Verilog/SV、VHDL、Scala HDL、Python HDL 和 BSV"
        parser.add_argument(
            "--backend",
            choices=["auto", "verilator", "pyslang", "static"],
            default="auto",
        )
    parser._positionals.title = "输入"
    parser._optionals.title = "选项"
    parser.add_argument("-h", "--help", action="help", help="显示帮助并退出")
    parser.add_argument(
        "-I",
        "--incdir",
        action="append",
        default=[],
        metavar="目录",
        help="额外头文件搜索路径，可重复",
    )
    parser.add_argument(
        "-D",
        "--define",
        action="append",
        default=[],
        metavar="宏名[=值]",
        help="预处理宏定义，可重复",
    )
    parser.add_argument(
        "-f",
        "--filelist",
        action="append",
        default=[],
        metavar="文件",
        help="读取 .f 文件列表（支持 +incdir+ / +define+ / -I / -D），可重复",
    )
    parser.add_argument("inputs", metavar="路径", nargs="*", help="HDL 文件或目录")
    parser.add_argument(
        "-o",
        "--output",
        metavar="文件",
        help="完整 IR 默认 ir_raw.json，概览默认标准输出",
    )
    parser.add_argument(
        "--top", default=None, metavar="模块", help="显式指定顶层模块名"
    )
    parser.add_argument(
        "--verilator",
        default="verilator",
        metavar="路径",
        help="Verilator 可执行文件路径（默认：verilator）",
    )
    parser.add_argument(
        "--from-ir", type=Path, help="从本次完整 IR 取摘要，不重复解析 RTL"
    )
    parser.add_argument(
        "--snapshot-root",
        type=Path,
        help="协作时记录独立 RTL 快照的版本，仅用于完整 IR",
    )
    parser.add_argument("--brief", action="store_true", help="按模块类型汇总端口与连接")
    parser.add_argument("--format", choices=["json", "md"], help="概览格式，默认 JSON")
    # 先取快照边界，避免为了展开 -f 而预先读取外部或嵌套的文件列表。
    tokens = sys.argv[1:] if argv is None else argv
    boundary = Parser(add_help=False, allow_abbrev=False)
    boundary.add_argument("--snapshot-root", type=Path)
    root = boundary.parse_known_args(tokens)[0].snapshot_root
    lists = set()
    try:
        args = parser.parse_intermixed_args(
            list(
                expand_lists(
                    tokens, lists, snapshot_root=root.resolve() if root else None
                )
            )
        )
    except (OSError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    if args.snapshot_root is not None:
        root = args.snapshot_root.resolve()
        if args.from_ir or args.brief:
            parser.error("--snapshot-root 仅用于从 RTL 生成完整 IR")
        if Path(args.output or "ir_raw.json").resolve().is_relative_to(root):
            parser.error("请将 IR 输出到 RTL 快照之外")
        try:
            require_inside(root, lists)
        except ValueError as exc:
            parser.error(str(exc))
    if args.format == "md" and not args.brief:
        parser.error("Markdown 需要 --brief")
    if args.from_ir:
        if (
            not args.brief
            or args.inputs
            or lists
            or args.define
            or args.top
            or args.incdir
        ):
            parser.error("--from-ir 仅配合 --brief 使用，不能另传 RTL 或修改配置")
    elif not args.inputs:
        parser.error("需要至少一个源码路径或 -f 文件列表")

    try:
        if args.from_ir:
            ir_raw = json.loads(args.from_ir.read_text(encoding="utf-8"))
            if not isinstance(ir_raw, dict) or ir_raw.get("schema_version") not in (
                "2.0",
                "2.1",
            ):
                raise ValueError("请提供完整 IR，不支持已精简的摘要")
            data = brief(ir_raw)
        else:
            ir_raw = (
                analyze(args)
                if not legacy
                else build_ir_raw(
                    args.inputs,
                    top_override=args.top,
                    verilator_bin=args.verilator,
                    incdirs=args.incdir,
                    defines=args.define,
                    snapshot_root=args.snapshot_root,
                )
            )
            if args.brief:
                data = brief(ir_raw)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1

    try:
        if args.brief:
            fmt = args.format or (
                "md" if (args.output or "").lower().endswith(".md") else "json"
            )
            content = (
                markdown(data)
                if fmt == "md"
                else json.dumps(data, ensure_ascii=False) + "\n"
            )
            if not args.output:
                sys.stdout.write(content)
                return 0
        else:
            content = json.dumps(ir_raw, indent=2, ensure_ascii=False) + "\n"
        out_path = Path(args.output or "ir_raw.json")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.exists():
            protected = (
                {args.from_ir}
                if args.from_ir
                else lists.union(
                    args.sources if not legacy else collect_files(args.inputs)
                )
            )
            if out_path.suffix.lower() in {
                ".v",
                ".sv",
                ".vh",
                ".svh",
                ".f",
                ".vhd",
                ".vhdl",
                ".scala",
                ".py",
                ".bsv",
            } or any(out_path.samefile(f) for f in protected):
                raise OSError(f"拒绝覆盖源码或文件列表：{out_path}")
        with tempfile.TemporaryDirectory(dir=out_path.parent) as tmp:
            staged = Path(tmp) / "result"
            staged.write_text(content, encoding="utf-8")
            staged.replace(out_path)
    except OSError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    if args.brief:
        return 0

    top_edges = len(ir_raw["scopes"].get(ir_raw["top_module"], {}).get("edges", []))
    print(
        f"已解析 {len(ir_raw['modules'])} 个模块、{len(ir_raw['scopes'])} 个作用域，"
        f"顶层模块={ir_raw['top_module']}（顶层边数={top_edges}），"
        f"摘要={ir_raw['raw_digest'][:19]}...。输出：{out_path}"
    )
    for w in ir_raw["parse_warnings"]:
        print(f"警告：{w}", file=sys.stderr)
    return 0
