"""按角色或专题查阅技能指南。"""

if __package__:
    from .hdl2diagram.collaboration.guides import main
else:
    from hdl2diagram.collaboration.guides import main

if __name__ == "__main__":
    raise SystemExit(main())
