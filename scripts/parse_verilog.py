"""兼容旧版 Verilator 调用。新任务请用 parse_hdl.py。"""

if __package__:
    from .hdl2diagram.ir.hardware import (
        brief as brief,
    )
    from .hdl2diagram.ir.hardware import (
        compute_canonical_digest as compute_canonical_digest,
    )
    from .hdl2diagram.analysis.cli import main as _main
    from .hdl2diagram.analysis.verilator import build_ir_raw as build_ir_raw
else:
    from hdl2diagram.ir.hardware import (
        brief as brief,
    )
    from hdl2diagram.ir.hardware import (
        compute_canonical_digest as compute_canonical_digest,
    )
    from hdl2diagram.analysis.cli import main as _main
    from hdl2diagram.analysis.verilator import build_ir_raw as build_ir_raw


def main(argv=None):
    return _main(argv, legacy=True)


if __name__ == "__main__":
    raise SystemExit(main())
