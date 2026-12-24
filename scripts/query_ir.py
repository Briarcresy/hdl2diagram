"""按作用域查询 Hardware IR。"""

if __package__:
    from .hdl2diagram.ir.query import main
else:
    from hdl2diagram.ir.query import main

if __name__ == "__main__":
    raise SystemExit(main())
