from __future__ import annotations

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from ..common import platform as tools
from ..ir.hardware import build_elaborated, compute_canonical_digest
from .expressions import expression, local_logic, walk
from .snapshot import require_inside, snapshot, snapshot_binding
from .inputs import collect


def get_verilator_version(verilator_bin: str) -> str:
    """获取本机 Verilator 版本字符串。"""
    proc = subprocess.run(
        [verilator_bin, "--version"],
        capture_output=True,
        text=True,
        timeout=tools.timeout(),
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"无法执行 {verilator_bin} --version：{proc.stderr.strip()}")
    return proc.stdout.strip().splitlines()[0] if proc.stdout.strip() else "unknown"


def run_verilator_json(
    files: list[Path],
    top_override: str | None,
    verilator_bin: str,
    incdirs=(),
    defines=(),
) -> dict[str, Any]:
    """调用 verilator --json-only 并返回解析后的 JSON AST。"""
    with tempfile.TemporaryDirectory(prefix="hdl2diagram_") as tmpdir:
        out_json = Path(tmpdir) / "ast.json"
        cmd = [
            verilator_bin,
            "--json-only",
            "--Mdir",
            str(Path(tmpdir) / "obj_dir"),
            "--json-only-output",
            str(out_json),
            "-Wno-fatal",
            "-Wno-lint",
        ]
        if top_override:
            cmd.extend(["--top-module", top_override])
        cmd.extend(f"-I{path}" for path in incdirs)
        cmd.extend(f"-D{macro}" for macro in defines)
        cmd.extend(str(f) for f in files)

        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=tools.timeout(),
            check=False,
        )
        if proc.returncode != 0 or not out_json.exists():
            err_msg = (proc.stderr or proc.stdout).strip()
            location = re.search(
                r"^%Error[^:]*: (.+?):(\d+):(\d+):", err_msg, re.MULTILINE
            )
            detail = ""
            if location:
                path, line, column = location.groups()
                detail = f"，请检查 {path} 第 {line} 行第 {column} 列"
            if "Cannot find include file" in err_msg:
                detail += "（缺少头文件，请使用 -I 指定目录）"
            elif "directive not defined" in err_msg:
                detail += "（宏未定义，请用 -D 补充，如 -D NAME=值）"
            elif "syntax error" in err_msg:
                detail += "（语法错误，若同时有宏或 package 报错，请先处理它们）"
            elif "Package/class" in err_msg and "not found" in err_msg:
                detail += "（找不到 package，请确认其源文件已在输入中）"
            errs = [
                line.strip()
                for line in err_msg.splitlines()
                if line.startswith("%Error")
            ]
            if top_override and re.search(r"top[- ]module.*not found", err_msg, re.I):
                detail += f"（无法找到顶层模块 {top_override}）"
            if errs:
                detail += "\nVerilator 原始报错（前 5 条）：\n  " + "\n  ".join(
                    errs[:5]
                )
            raise RuntimeError(
                f"Verilator 解析失败（退出码 {proc.returncode}）{detail}"
            )

        ast = json.loads(out_json.read_text(encoding="utf-8"))
        # 文件标识只在本次 AST 内有效，临时目录清理前取出映射。
        meta = next((Path(tmpdir) / "obj_dir").glob("*.tree.meta.json"), None)
        if meta:
            ast["source_map"] = {
                key: f["filename"]
                for key, f in json.loads(meta.read_text(encoding="utf-8"))
                .get("files", {})
                .items()
                if "filename" in f
            }
        ast["frontend_warnings"] = [
            line for line in proc.stderr.splitlines() if line.startswith("%Warning")
        ]
        return ast


def build_type_map(ast: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """从 miscsp 的 TYPETABLE 中建立 dtype addr -> 类型信息映射。"""
    type_map: dict[str, dict[str, Any]] = {}
    for item in ast.get("miscsp", []):
        if item.get("type") == "TYPETABLE":
            for t in item.get("typesp", []):
                addr = t.get("addr")
                if addr:
                    type_map[addr] = t
    return type_map


def resolve_width(
    dtype_addr: str | None, type_map: dict[str, dict[str, Any]]
) -> tuple[int | None, str | None]:
    """根据 dtypep 地址解析精确位宽与范围字符串（例如 8, '7:0'）。"""
    if not dtype_addr or dtype_addr not in type_map:
        return None, None
    t = type_map[dtype_addr]
    if t["type"] in ("REFDTYPE", "ENUMDTYPE"):
        return resolve_width(t.get("refDTypep") or t.get("subDTypep"), type_map)
    if t["type"] == "STRUCTDTYPE" and t.get("packed"):
        members = [
            resolve_width(m.get("refDTypep") or m.get("subDTypep"), type_map)[0]
            for m in t.get("membersp", ())
        ]
        if members and all(members):
            return sum(members), None
        return None, None
    if t["type"] in ("PACKARRAYDTYPE", "UNPACKARRAYDTYPE"):
        dim = t.get("declRange", "")
        bits, inner = resolve_width(t.get("refDTypep") or t.get("subDTypep"), type_map)
        bounds = re.fullmatch(r"\[(-?\d+):(-?\d+)\]", dim)
        if t["type"] == "UNPACKARRAYDTYPE":
            packed, _, rest = (inner or "").partition(" unpacked ")
            return None, f"{packed} unpacked {dim}{rest}"
        if not bounds or bits is None:
            return None, dim
        hi, lo = map(int, bounds.groups())
        return bits * (abs(hi - lo) + 1), dim + (
            f"[{inner}]" if inner and not inner.startswith("[") else inner or ""
        )
    rng = t.get("range")
    if isinstance(rng, str) and ":" in rng:
        parts = rng.split(":", 1)
        try:
            hi = int(parts[0].strip())
            lo = int(parts[1].strip())
            return abs(hi - lo) + 1, rng
        except ValueError:
            return None, rng
    if t.get("type") == "BASICDTYPE":
        return 1, None
    # 处理打包/非打包数组等复合类型，向下追踪 subDTypep
    sub = t.get("subDTypep")
    if sub:
        sub_bits, sub_rng = resolve_width(sub, type_map)
        return sub_bits, rng or sub_rng
    return None, rng


def array_shape(addr, types):
    """非打包数组按声明顺序保存外层维度与单元素宽度，不把整个存储器当作向量。"""
    dims = []
    while addr in types:
        dtype = types[addr]
        if dtype["type"] == "UNPACKARRAYDTYPE":
            dims.append(dtype.get("declRange", ""))
        elif dtype["type"] != "REFDTYPE":
            break
        addr = dtype.get("refDTypep") or dtype.get("subDTypep")
    if not dims:
        return {}
    bits, dim = resolve_width(addr, types)
    return dict(unpacked_dims=dims, element_bits=bits, element_range=dim)


def module_items(stmts, prefix=""):
    """生成块不是子模块。逐层保留展开后的名字和索引，避免同名局部线网互连。"""
    for stmt in stmts:
        if stmt["type"] == "GENBLOCK":
            block = stmt.get("name", "")
            yield from module_items(
                stmt.get("itemsp", ()), prefix + (block + "." if block else "")
            )
        else:
            yield prefix, stmt


def member_refs(items, names, nets, types, source):
    """解析作用域内的接口成员和生成块引用。不同实例可能共用同一成员声明地址。"""
    interfaces = {
        names[v["addr"]]
        for _, v in items
        if v["type"] == "VAR" and v.get("varType") == "IFACEREF" and v.get("addr")
    }
    missing = {}
    for prefix, item in items:
        for ref in walk(item):
            if ref["type"] != "VARXREF":
                continue
            base = re.sub(r"__BRA__(-?\d+)__KET__", r"[\1]", ref.get("dotted", ""))
            field = ref["name"]
            parent = prefix.rstrip(".")
            while True:
                path = (parent + "." if parent else "") + base
                full = path + "." + field
                if path in interfaces:
                    width, dim = resolve_width(ref.get("dtypep"), types)
                    nets.setdefault(
                        full,
                        dict(
                            width_bits=width,
                            range=dim,
                            source=source(ref),
                            **array_shape(ref.get("dtypep"), types),
                        ),
                    )
                    names[ref["addr"]] = full
                    break
                if full == names.get(ref.get("varp")) and full in nets:
                    names[ref["addr"]] = full
                    break
                if not parent:
                    # 跨子模块的层次引用不能冒充本层同名网线。
                    missing.setdefault(full, source(ref))
                    break
                parent = parent.rpartition(".")[0]
    return missing


def normalize_direction(raw_dir: str | None) -> str:
    """规范化 Verilator 端口方向字段。"""
    mapping = {
        "INPUT": "input",
        "OUTPUT": "output",
        "INOUT": "inout",
    }
    return mapping.get((raw_dir or "").upper(), "unknown")


def interface_roles(modules, type_map):
    """按 AST 地址关联 modport 与真实成员，避免不同接口的同名角色混用。"""
    roles = {}
    for mod in modules:
        if mod["type"] != "IFACE":
            continue
        variables = {
            st["addr"]: st
            for st in mod.get("stmtsp", [])
            if st.get("type") == "VAR" and st.get("addr")
        }
        for role in mod.get("stmtsp", []):
            if role["type"] != "MODPORT" or not role.get("addr"):
                continue
            members = {}
            complete = True
            for ref in role.get("varsp", []):
                var = variables.get(ref.get("varp"))
                direction = normalize_direction(ref.get("direction"))
                if (
                    not var
                    or direction == "unknown"
                    or ref.get("type") != "MODPORTVARREF"
                ):
                    complete = False
                    continue
                members[var["name"]] = {
                    "direction": direction,
                    "width_bits": resolve_width(var.get("dtypep"), type_map)[0],
                }
            roles[role["addr"]] = (members, complete and bool(members))
    return roles


def build_ir_raw(
    inputs: list[str],
    top_override: str | None = None,
    verilator_bin: str = "verilator",
    incdirs=(),
    defines=(),
    snapshot_root=None,
) -> dict[str, Any]:
    """执行完整解析流程并返回 ir_raw 字典。"""
    if snapshot_root is not None:
        snapshot_root = Path(snapshot_root).resolve()
        require_inside(snapshot_root, [*inputs, *incdirs])
        source_key, _ = snapshot(snapshot_root)
    sources = collect(inputs)
    files = sources.ordered_sv()
    ir_raw = build(
        files,
        sources.header_dirs,
        top_override,
        verilator_bin,
        incdirs,
        defines,
        snapshot_root,
    )
    if snapshot_root is not None:
        if snapshot(snapshot_root)[0] != source_key:
            raise ValueError("解析期间 RTL 快照发生变化，请重新解析")
        root = Path(os.path.commonpath([f.parent for f in files]))
        ir_raw["snapshot"] = snapshot_binding(
            ir_raw, source_key, root.relative_to(snapshot_root).as_posix()
        )
    return ir_raw


def build(
    files, header_dirs, top_override, verilator_bin, incdirs, defines, snapshot_root
):
    """仅编译输入层给出的有序清单，不重新遍历目录。"""
    if not files:
        raise ValueError("未在输入路径中找到任何 .v 或 .sv 文件。")
    resolved = tools.executable(verilator_bin)
    if resolved is None:
        raise RuntimeError(f"未找到 Verilator 可执行文件：{verilator_bin}")

    verilator_bin = resolved
    # 显式目录优先，随后按稳定顺序搜索源文件和头文件目录。
    search = [Path(d).resolve() for d in incdirs]
    for directory in search:
        if not directory.is_dir():
            raise ValueError(f"包含目录不存在：{directory}")
    search.extend(f.parent for f in files)
    search.extend(header_dirs)
    root = Path(os.path.commonpath([f.parent for f in files]))
    verilator_ver = get_verilator_version(verilator_bin)
    ast = run_verilator_json(
        files, top_override, verilator_bin, dict.fromkeys(search), defines
    )
    if snapshot_root is not None:
        require_inside(
            snapshot_root,
            (p for p in ast.get("source_map", {}).values() if not p.startswith("<")),
        )
    type_map = build_type_map(ast)
    warnings: list[str] = list(ast["frontend_warnings"])

    def source(stmt):
        part, _, pos = stmt.get("loc", "").partition(",")
        name = ast.get("source_map", {}).get(part)
        if not name or name.startswith("<"):
            return ""
        return f"{os.path.relpath(name, root)}:{pos.partition(':')[0]}"

    raw_modules = [m for m in ast.get("modulesp", []) if m.get("type") != "PACKAGE"]
    if not raw_modules:
        raise RuntimeError("Verilator AST 中未找到任何模块。")

    # 先建立 addr -> 模块名与端口方向映射
    roles = interface_roles(raw_modules, type_map)
    mod_addr_to_name: dict[str, str] = {}
    port_by_addr = {}
    mod_port_info: dict[str, dict[str, dict[str, Any]]] = {}

    for m in raw_modules:
        m_name = m.get("name", "")
        if m.get("addr"):
            mod_addr_to_name[m["addr"]] = m_name
        p_info: dict[str, dict[str, Any]] = {}
        for st in m.get("stmtsp", []):
            if (
                st.get("type") == "VAR"
                and st.get("varType") == "IFACEREF"
                and st.get("declDirection") in ("INPUT", "OUTPUT", "INOUT")
            ):
                dtype = type_map.get(st.get("dtypep"), {})
                members, complete = roles.get(dtype.get("modportp"), ({}, False))
                if st.get("addr"):
                    port_by_addr[st["addr"]] = st["name"]
                p_info[st["name"]] = {
                    "interface": {
                        "type": dtype.get("ifaceName"),
                        "modport": dtype.get("modportName"),
                        "members": members,
                        "complete": complete,
                    }
                }
                continue
            if st.get("type") == "VAR" and st.get("direction") in (
                "INPUT",
                "OUTPUT",
                "INOUT",
            ):
                w_bits, rng = resolve_width(st.get("dtypep"), type_map)
                if st.get("addr"):
                    port_by_addr[st["addr"]] = st["name"]
                p_info[st["name"]] = {
                    "direction": normalize_direction(st.get("direction")),
                    "width_bits": w_bits,
                    "range": rng,
                    **array_shape(st.get("dtypep"), type_map),
                }
        mod_port_info[m_name] = p_info

    modules_by_origin = {
        m["name"]: m.get("verilogName", m.get("origName", m["name"]))
        for m in raw_modules
    }
    modules_by_name: dict[str, dict[str, Any]] = {}
    top_candidates: list[str] = []

    for m in raw_modules:
        m_name = m.get("name", "")
        level = m.get("level")
        if level == 1 and m["type"] == "MODULE":
            top_candidates.append(m_name)

        parameters: list[dict[str, Any]] = []
        ports: list[dict[str, Any]] = []
        instances: list[dict[str, Any]] = []
        assigns: list[dict[str, Any]] = []

        items = list(module_items(m.get("stmtsp", [])))
        names = {
            st["addr"]: prefix + st["name"]
            for prefix, st in items
            if st["type"] == "VAR" and st.get("addr")
        }
        nets = {}
        for _, st in items:
            if (
                st["type"] != "VAR"
                or st.get("isParam")
                or st.get("varType") == "GENVAR"
            ):
                continue
            width, dim = resolve_width(st.get("dtypep"), type_map)
            net = names[st["addr"]]
            nets[net] = dict(
                width_bits=width,
                range=dim,
                source=source(st),
                **array_shape(st.get("dtypep"), type_map),
            )
            # 常量连续赋值可能已折叠进声明，不能把一般 initial 当成持续驱动。
            if st.get("isConst") and st.get("valuep"):
                val = expression(st["valuep"], names, type_map)
                if val["kind"] == "const":
                    assigns.append(
                        dict(
                            kind="const",
                            source=source(st["valuep"][0]),
                            lhs=net,
                            lhs_expr=net,
                            outputs=[net],
                            raw_expr=val["raw_expr"],
                            rhs_refs=[],
                            op="CONST",
                        )
                    )
        unresolved = member_refs(items, names, nets, type_map, source)
        for ref, loc in unresolved.items():
            warnings.append(f"作用域 '{m_name}' 的层次引用 {ref} 待核实（{loc}）。")
        for prefix, st in items:
            stype = st.get("type")
            if stype == "VAR":
                w_bits, rng = resolve_width(st.get("dtypep"), type_map)
                if st.get("isParam") and not prefix:
                    values = st.get("valuep", [])
                    literal = (
                        values[0].get("name")
                        if len(values) == 1 and values[0].get("type") == "CONST"
                        else None
                    )
                    parameters.append(
                        {
                            "name": st.get("name", ""),
                            "value": literal,
                            "local": not st.get(
                                "isGParam", st.get("varType") == "GPARAM"
                            ),
                            "source": source(st),
                            "width_bits": w_bits,
                            "range": rng,
                        }
                    )
                elif st.get("direction") in ("INPUT", "OUTPUT", "INOUT"):
                    ports.append(
                        {
                            "name": st.get("name", ""),
                            "direction": normalize_direction(st.get("direction")),
                            "width_bits": w_bits,
                            "range": rng,
                            **array_shape(st.get("dtypep"), type_map),
                            "var_type": st.get("varType", "WIRE"),
                            "source": source(st),
                        }
                    )
            elif stype == "CELL":
                sub_mod_name = mod_addr_to_name.get(
                    st.get("modp", ""), st.get("modName", "unknown")
                )
                sub_ports = mod_port_info.get(sub_mod_name, {})
                pins: list[dict[str, Any]] = []
                for pin in st.get("pinsp", []):
                    # 位置实参在 AST 中名为 __pinNumberN，按形参地址恢复声明名。
                    port_name = port_by_addr.get(
                        pin.get("modVarp"), pin.get("name", "")
                    )
                    exprp = pin.get("exprp", [])
                    sp = sub_ports.get(port_name, {})
                    pdir = sp.get("direction", "unknown")
                    shape = {
                        k: sp[k]
                        for k in ("unpacked_dims", "element_bits", "element_range")
                        if k in sp
                    }
                    w_bits = sp.get("width_bits")
                    if not exprp:
                        pins.append(
                            {
                                "port": port_name,
                                "direction": pdir,
                                "kind": "unconnected",
                                "source": source(pin),
                                "range": sp.get("range"),
                                **shape,
                                "refs": [],
                                "raw_expr": "",
                                "width_bits": w_bits,
                            }
                        )
                        continue
                    binding = expression(exprp, names, type_map)
                    if binding["kind"] == "unknown":
                        warnings.append(
                            f"{m_name}.{prefix}{st['name']}.{port_name} 的绑定待核实（{source(pin)}）：{binding['raw_expr']}"
                        )
                    pins.append(
                        {
                            "port": port_name,
                            "direction": pdir,
                            "source": source(pin),
                            "range": sp.get("range"),
                            **shape,
                            "width_bits": w_bits,
                            **(
                                {"interface": sp["interface"]}
                                if "interface" in sp
                                else {}
                            ),
                            **binding,
                        }
                    )
                instances.append(
                    {
                        "instance_name": prefix + st.get("name", ""),
                        "source": source(st),
                        "module_type": sub_mod_name,
                        "orig_module_type": modules_by_origin.get(
                            sub_mod_name, sub_mod_name
                        ),
                        "loc": st.get("loc", ""),
                        "pins": pins,
                    }
                )
            elif stype in ("ALWAYS", "ASSIGNW"):
                assigns.extend(local_logic(st, names, source, nets, type_map))

        uncertain = [a for a in assigns if a["kind"] == "unknown"]
        if uncertain:
            warnings.append(
                f"作用域 '{m_name}' 有 {len(uncertain)} 处赋值不能完整还原，如 {uncertain[0]['source']}。"
            )
        modules_by_name[m_name] = {
            "name": m_name,
            "kind": m["type"],
            "orig_name": modules_by_origin[m_name],
            "source": source(m),
            "level": level,
            "loc": m.get("loc", ""),
            "parameters": parameters,
            "interface_ports": {
                k: v for k, v in mod_port_info[m_name].items() if "interface" in v
            },
            "ports": ports,
            "instances": instances,
            "assigns": assigns,
            "nets": nets,
            "unresolved_refs": unresolved,
        }

    # 顶层模块校验
    if top_override:
        if top_override not in modules_by_name:
            raise ValueError(f"指定的顶层模块 '{top_override}' 不存在于解析结果中。")
        top_module = top_override
    else:
        if len(top_candidates) == 1:
            top_module = top_candidates[0]
        elif len(top_candidates) > 1:
            detail = "；".join(
                f"{c}（{len(modules_by_name[c]['instances'])} 个子实例）"
                for c in top_candidates
            )
            raise ValueError(
                f"检测到多个候选顶层模块：{detail}请使用 --top 显式指定，"
                "请根据绘图目标和工程入口选择，也可指定内部模块。"
            )
        else:
            top_module = next(iter(modules_by_name.keys()))

    ir_raw = build_elaborated(
        modules_by_name,
        top_module,
        warnings,
        frontend="verilator --json-only",
        version=verilator_ver,
        defines=defines,
        incdirs=incdirs,
        files=files,
        root=root,
    )
    ir_raw["raw_digest"] = compute_canonical_digest(ir_raw)
    return ir_raw
