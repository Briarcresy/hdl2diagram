"""列出本机可用的 HDL 前端和绘图工具，不安装依赖。"""

import argparse
from importlib.metadata import version, PackageNotFoundError
import json
import platform
from hdl2diagram.platform_tools import executable


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    report = dict(
        system=platform.system(), python=platform.python_version(), static=True
    )
    for tool in ("verilator", "inkscape", "rsvg-convert", "browser"):
        report[tool] = executable(tool)
    for pkg in ("pyslang", "Pillow", "playwright"):
        try:
            report[pkg] = version(pkg)
        except PackageNotFoundError:
            report[pkg] = None
    if report["playwright"] and not report["browser"]:
        report["browser"] = "请试导出以确认 Playwright 的 Chromium 可用"
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
