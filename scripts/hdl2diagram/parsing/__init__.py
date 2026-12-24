"""选择解析前端，按配置合并展开结果和源码线索。"""

import os
from importlib.util import find_spec
from pathlib import Path

from .. import platform_tools as tools
from ..hardware_ir import compute_canonical_digest
from ..rtl_snapshot import require_inside, snapshot_binding
from ..rtl_snapshot import snapshot as read_snapshot
from . import inputs, pyslang, static, verilator


def analyze(args):
    snapshot = args.snapshot_root
    if snapshot:
        snapshot = snapshot.resolve()
        require_inside(snapshot, [*args.inputs, *args.incdir])
        key, _ = read_snapshot(snapshot)
    files = inputs.collect(args.inputs)
    args.sources = set(files)
    root = Path(os.path.commonpath([f.parent for f in files]))
    sv = [f for f in files if f.suffix.lower() in inputs.HDL_EXTENSIONS]
    other = [f for f in files if f.suffix.lower() not in inputs.HDL_EXTENSIONS]
    backend = args.backend
    if backend == "auto":
        if not sv:
            backend = "static"
        elif tools.executable(args.verilator) or args.verilator != "verilator":
            backend = "verilator"
        elif find_spec("pyslang"):
            backend = "pyslang"
        else:
            backend = "static"
    if backend == "static":
        if args.define or args.incdir:
            raise ValueError("静态分析无法应用 -D/-I，请使用编译前端")
        raw = static.build_ir_fallback(files, args.top)
        for mod in raw["modules"].values():
            mod.update(kind="MODULE", interface_ports={})
        for scope in raw["scopes"].values():
            scope["interface_bindings"] = {}
        raw["config"] = {}
        raw["parse_warnings"].insert(
            0, "静态推断，未展开参数、生成逻辑或宏，不能用于设计图核线。"
        )
        level = "structural" if sv and not other else "semantic"
    else:
        if not sv:
            raise ValueError("该后端需要 Verilog/SystemVerilog")
        if backend == "verilator":
            sources = [
                p
                for p in args.inputs
                if Path(p).is_dir() or Path(p).suffix.lower() in inputs.HDL_EXTENSIONS
            ]
            raw = verilator.build_ir_raw(
                sources, args.top, args.verilator, args.incdir, args.define
            )
            base = Path(os.path.commonpath([f.parent for f in sv]))
            sv = [base / name for name in raw["source_files"]]
        else:
            try:
                raw = pyslang.build(sv, args)
            except ImportError as exc:
                raise ValueError(
                    "pyslang 后端需要 pyslang 11，请检查 Python 环境"
                ) from exc
        level = "elaborated"
        if other:
            hints = static.build_ir_fallback(other)
            raw["semantic_sources"] = dict(
                files=[f.relative_to(root).as_posix() for f in other],
                modules=hints["modules"],
                scopes=hints["scopes"],
            )
            raw["parse_warnings"].extend(
                [
                    "生成器与其他 HDL 仅供语义参考，需核实版本及配置。",
                    *hints["parse_warnings"],
                ]
            )
        raw["source_files"] = [f.relative_to(root).as_posix() for f in sv + other]
    raw["analysis_level"] = level
    raw["capabilities"] = dict(
        design=level == "elaborated", local_logic=backend == "verilator"
    )
    raw["parser"]["backend"] = backend
    raw["raw_digest"] = compute_canonical_digest(raw)
    if snapshot:
        raw["snapshot"] = snapshot_binding(
            raw, key, root.relative_to(snapshot).as_posix()
        )
    return raw
