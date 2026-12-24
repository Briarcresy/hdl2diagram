#!/usr/bin/env python3
"""命令行入口，保留原有 Python 调用方式。"""

if __package__:
    from .hdl2diagram.visualization import schematic as _impl
else:
    from hdl2diagram.visualization import schematic as _impl

main = _impl.main


def __getattr__(name):
    return getattr(_impl, name)


if __name__ == "__main__":
    raise SystemExit(main())
