"""多 HDL 统一解析入口。"""

if __package__:
    from .hdl2diagram.analysis.cli import main
else:
    from hdl2diagram.analysis.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
