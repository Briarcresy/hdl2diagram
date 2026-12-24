"""多 HDL 统一解析入口。"""

if __package__:
    from .hdl2diagram.parsing.cli import main
else:
    from hdl2diagram.parsing.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
