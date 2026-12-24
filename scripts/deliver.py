#!/usr/bin/env python3
"""命令行入口，保留原有 Python 调用方式。"""

import sys
import subprocess

if __package__:
    from .hdl2diagram.collaboration import delivery as _impl
else:
    from hdl2diagram.collaboration import delivery as _impl

main = _impl.main


def __getattr__(name):
    return getattr(_impl, name)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"交付失败：{exc}")
