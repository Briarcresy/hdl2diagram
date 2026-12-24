"""统一 HDL 入口。生成器仅做静态分析，编译错误不得自动降级。"""

from importlib.util import find_spec
import os
from pathlib import Path


if __package__:
    from . import parse_verilog as rtl
    from .hdl2diagram import hdl_static as static, slang
else:
    import parse_verilog as rtl
    from hdl2diagram import hdl_static as static, slang

EXT = {".vhd", ".vhdl", ".scala", ".py", ".bsv"} | rtl.HDL_EXTENSIONS


def collect(inputs):
    files = {}
    for name in inputs:
        p = Path(name)
        if not p.exists():
            raise FileNotFoundError(p)
        for f in sorted(p.rglob("*")) if p.is_dir() else [p]:
            if not f.is_file() or f.suffix.lower() not in EXT:
                continue
            if f.suffix.lower() == ".py" and not static.is_hdl_python_file(f):
                continue
            if (
                f.suffix.lower() == ".scala"
                and p.is_dir()
                and not static.detect_scala_hdl_lang(
                    f.read_text(encoding="utf-8", errors="replace")
                )
            ):
                continue
            files[f.resolve()] = None
    if not files:
        raise ValueError("没有识别到支持的 HDL 文件")
    return list(files)


def analyze(args):
    snapshot = args.snapshot_root
    if snapshot:
        snapshot = snapshot.resolve()
        rtl.require_inside(snapshot, [*args.inputs, *args.incdir])
        key, _ = rtl.snapshot(snapshot)
    files = collect(args.inputs)
    args.sources = set(files)
    root = Path(os.path.commonpath([f.parent for f in files]))
    sv = [f for f in files if f.suffix.lower() in rtl.HDL_EXTENSIONS]
    other = [f for f in files if f.suffix.lower() not in rtl.HDL_EXTENSIONS]
    backend = args.backend
    if backend == "auto":
        if not sv:
            backend = "static"
        elif rtl.tools.executable(args.verilator) or args.verilator != "verilator":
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
            inputs = [
                p
                for p in args.inputs
                if Path(p).is_dir() or Path(p).suffix.lower() in rtl.HDL_EXTENSIONS
            ]
            raw = rtl.build_ir_raw(
                inputs, args.top, args.verilator, args.incdir, args.define
            )
            sv = list(dict.fromkeys(rtl.collect_files(inputs)))
        else:
            try:
                raw = slang.build(sv, args, rtl)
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
    raw["raw_digest"] = rtl.compute_canonical_digest(raw)
    if snapshot:
        raw["snapshot"] = rtl.snapshot_binding(
            raw, key, root.relative_to(snapshot).as_posix()
        )
    return raw


if __name__ == "__main__":
    raise SystemExit(rtl.main(analyze=analyze))
