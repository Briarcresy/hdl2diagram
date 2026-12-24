#!/usr/bin/env python3
"""基于 `verilator --json-only` 的确定性 Verilog/SystemVerilog 解析脚本，输出 ir_raw.json。

默认保留完整结构与旧版摘要，--brief 提供架构概览。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex

if __package__:
    from .hdl2diagram import platform_tools as tools
else:
    from hdl2diagram import platform_tools as tools
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

if __package__:
    from .hdl2diagram.rtl_snapshot import snapshot_binding, require_inside, snapshot
    from .hdl2diagram.rtl_timing import annotate_timing, name_role
    from .hdl2diagram.rtl_expr import expression, local_logic, walk
else:
    from hdl2diagram.rtl_snapshot import snapshot_binding, require_inside, snapshot
    from hdl2diagram.rtl_timing import annotate_timing, name_role
    from hdl2diagram.rtl_expr import expression, local_logic, walk

HDL_EXTENSIONS = {".v", ".sv"}


def collect_files(inputs: list[str]) -> list[Path]:
    """收集输入路径下的所有 .v / .sv 文件。"""
    files: list[Path] = []
    for raw in inputs:
        p = Path(raw)
        if not p.exists():
            raise FileNotFoundError(f"输入路径不存在：{p}")
        if p.is_file():
            files.append(p.resolve())
        else:
            files.extend(
                order_files(
                    sorted(
                        f.resolve()
                        for f in p.rglob("*")
                        if f.suffix.lower() in HDL_EXTENSIONS
                    )
                )
            )
    if not files:
        raise ValueError("未在输入路径中找到任何 .v 或 .sv 文件。")
    return files


def order_files(files: list[Path]) -> list[Path]:
    """仅在扫描目录时，将可识别的包依赖移到使用者之前。"""
    pkg_re = re.compile(r"^\s*package\s+(?:(?:automatic|static)\s+)?(\w+)", re.M)
    texts, defined = {}, {}
    for f in files:
        try:
            texts[f] = re.sub(
                r"//[^\n]*|/\*[\s\S]*?\*/",
                " ",
                f.read_text(encoding="utf-8", errors="replace"),
            )
        except OSError:
            texts[f] = ""
        for name in pkg_re.findall(texts[f]):
            defined[name] = f
    dependencies = re.compile(r"\b(\w+)\s*::")
    ordered, state = [], {}

    def visit(f: Path) -> None:
        if state.get(f):
            return
        state[f] = True
        for name in dependencies.findall(texts[f]):
            owner = defined.get(name)
            if owner and owner != f:
                visit(owner)
        ordered.append(f)

    for f in files:
        visit(f)
    return ordered


def expand_lists(tokens, lists, stack=(), snapshot_root=None):
    """在原位置展开文件列表。列表内路径相对于列表所在目录。"""
    it = iter(tokens)
    for token in it:
        if token == "--":
            yield token
            yield from it
            return
        if token in ("-f", "--filelist", "-F"):
            name = next(it, "")
        elif token.startswith(("-f", "-F", "--filelist=")):
            name = token.split("=", 1)[1] if token.startswith("--") else token[2:]
        else:
            yield token
            continue
        if not name:
            raise ValueError("缺少文件列表路径")
        path = Path(name).resolve()
        if snapshot_root is not None:
            require_inside(snapshot_root, [path])
        if path in stack:
            raise ValueError(f"文件列表循环引用：{path}")
        lists.add(path)
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                lexer = shlex.shlex(line, posix=True)
                lexer.whitespace_split = True
                if os.name == "nt":
                    lexer.escape = ""
                words = iter(lexer)

                def relative(v):
                    return str(path.parent / os.path.expandvars(v))

                for word in words:
                    if word.startswith("//"):
                        break
                    if word.startswith(("-I", "-D", "-f", "-F")):
                        flag = word[:2]
                        val = word[2:] or next(words, "")
                        if not val or val.startswith("//"):
                            raise ValueError(f"{flag} 缺少参数")
                        if flag in ("-f", "-F"):
                            yield from expand_lists(
                                [flag, relative(val)],
                                lists,
                                stack + (path,),
                                snapshot_root,
                            )
                        else:
                            yield flag + (relative(val) if flag == "-I" else val)
                    elif word.startswith(("+incdir+", "+define+")):
                        for val in word[8:].split("+"):
                            if val:
                                yield (
                                    "-I" + relative(val)
                                    if word.startswith("+incdir+")
                                    else "-D" + val
                                )
                    elif word.startswith(("-", "+")):
                        raise ValueError(f"不支持的文件列表选项 {word}")
                    else:
                        yield relative(word)
            except ValueError as exc:
                raise ValueError(f"{path}:{n}：{exc}") from exc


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


def derive_scope(
    mod_data: dict[str, Any],
    modules_by_name: dict[str, dict[str, Any]],
    warnings: list[str],
) -> dict[str, Any]:
    """为单个模块生成确定性的单层节点与有向/双向边列表。"""
    mod_name = mod_data["name"]
    nodes = [mod_name] + [inst["instance_name"] for inst in mod_data["instances"]]

    # 线网 -> 驱动端列表 / 负载端列表 / 双向端列表
    drivers: dict[str, list[dict[str, Any]]] = defaultdict(list)
    sinks: dict[str, list[dict[str, Any]]] = defaultdict(list)
    bidirs: dict[str, list[dict[str, Any]]] = defaultdict(list)

    bindings = defaultdict(list)

    def bind_interface(net, port, ep):
        role = port["interface"]
        boundary = ep["kind"] == "boundary"
        bindings[net].append({**ep, **role})
        if not role["complete"]:
            warnings.append(
                f"作用域 '{mod_name}' 中实例 '{ep['instance']}' 的端口 '{ep['port']}' 接口方向未完全确认，仅保留可核实的成员。"
            )
        for name, member in role["members"].items():
            direction = member["direction"]
            if direction == "inout":
                target = bidirs
            elif (direction == "input") == boundary:
                target = drivers
            else:
                target = sinks
            target[f"{net}.{name}"].append(
                {
                    **ep,
                    "port": ep["port"] + "." + name,
                    "width_bits": member["width_bits"],
                }
            )

    for name, port in mod_data["interface_ports"].items():
        bind_interface(
            name,
            port,
            {
                "instance": mod_name,
                "module": mod_name,
                "kind": "boundary",
                "port": name,
            },
        )

    # 1. 顶层（当前作用域）端口作为外部边界端点
    for p in mod_data["ports"]:
        net = p["name"]
        ep = {
            "instance": mod_name,
            "port": p["name"],
            "module": mod_name,
            "kind": "boundary",
            "width_bits": p["width_bits"],
        }
        if p["direction"] == "input":
            drivers[net].append(ep)
        elif p["direction"] == "output":
            sinks[net].append(ep)
        elif p["direction"] == "inout":
            bidirs[net].append(ep)

    # 2. 处理简单连续赋值（assign lhs = rhs）的线网别名传播
    assign_aliases: dict[str, list[str]] = defaultdict(list)
    for asg in mod_data.get("assigns", []):
        if asg["kind"] != "alias":
            continue
        lhs = asg["lhs"]
        for rhs in asg["rhs_refs"]:
            if lhs and rhs and lhs != rhs:
                assign_aliases[lhs].append(rhs)

    # 3. 子模块实例端口绑定
    for inst in mod_data["instances"]:
        for pin in inst["pins"]:
            if pin["kind"] != "net":
                continue
            ep = {
                "instance": inst["instance_name"],
                "port": pin["port"],
                "module": inst["module_type"],
                "kind": "instance",
                "width_bits": pin["width_bits"],
            }
            if "interface" in pin:
                if pin["kind"] == "net":
                    bind_interface(pin["refs"][0], pin, ep)
                else:
                    warnings.append(
                        f"作用域 '{mod_name}' 中实例 '{ep['instance']}' 的端口 '{ep['port']}' 接口表达式无法确认。"
                    )
                continue
            pdir = pin["direction"]
            for ref in pin["refs"]:
                if pdir == "output":
                    drivers[ref].append(ep)
                elif pdir == "input":
                    sinks[ref].append(ep)
                elif pdir == "inout":
                    bidirs[ref].append(ep)
                else:
                    warnings.append(
                        f"作用域 '{mod_name}' 中实例 '{inst['instance_name']}' 的端口 '{pin['port']}' 方向未知，已跳过以避免生成假边。"
                    )

    # 双向焊盘是传播边界，读回来自焊盘本身，不把三态输出回灌为新的内部驱动。
    # 一条组合赋值可依赖多个端口，这些依赖并非多个独立电气驱动。
    for net, endpoints in drivers.items():
        if len(endpoints) > 1:
            warnings.append(
                f"作用域 '{mod_name}' 中线网 '{net}' 存在多驱动端（{len(endpoints)} 个），请检查 RTL。"
            )
    # 不动点传播支持多级别名链条。
    changed = True
    while changed:
        changed = False
        for lhs, rhs_list in assign_aliases.items():
            for rhs in rhs_list:
                for drv in bidirs.get(rhs) or drivers.get(rhs, []):
                    if drv not in drivers[lhs]:
                        drivers[lhs].append(drv)
                        changed = True

    edges: list[dict[str, Any]] = []
    edge_idx = 0
    all_nets = sorted(set(drivers.keys()) | set(sinks.keys()) | set(bidirs.keys()))

    for net in all_nets:
        net_drivers = drivers.get(net, [])
        net_sinks = sinks.get(net, [])
        net_bidirs = bidirs.get(net, [])

        # 双向端口对单向负载供数，也可接收单向驱动。两个双向端点只在下方配对一次。
        for src in net_drivers + net_bidirs:
            for dst in net_sinks + net_bidirs:
                if src in net_bidirs and dst in net_bidirs:
                    continue
                if src["instance"] == dst["instance"] and src["port"] == dst["port"]:
                    continue
                width_bits = (
                    src["width_bits"]
                    if src["width_bits"] is not None
                    else dst["width_bits"]
                )
                edges.append(
                    {
                        "id": f"{mod_name}::e{edge_idx}",
                        "net": net,
                        "width_bits": width_bits,
                        "from": {
                            "instance": src["instance"],
                            "port": src["port"],
                            "module": src["module"],
                            "kind": src["kind"],
                        },
                        "to": {
                            "instance": dst["instance"],
                            "port": dst["port"],
                            "module": dst["module"],
                            "kind": dst["kind"],
                        },
                        "direction": "directed",
                        "kind": "point_to_point" if len(net_sinks) == 1 else "fanout",
                    }
                )
                edge_idx += 1

        # 双向边：inout 端点两两连接，不伪造单向流
        if len(net_bidirs) >= 2:
            for i in range(len(net_bidirs)):
                for j in range(i + 1, len(net_bidirs)):
                    a, b = net_bidirs[i], net_bidirs[j]
                    edges.append(
                        {
                            "id": f"{mod_name}::e{edge_idx}",
                            "net": net,
                            "width_bits": a["width_bits"] or b["width_bits"],
                            "from": {
                                "instance": a["instance"],
                                "port": a["port"],
                                "module": a["module"],
                                "kind": a["kind"],
                            },
                            "to": {
                                "instance": b["instance"],
                                "port": b["port"],
                                "module": b["module"],
                                "kind": b["kind"],
                            },
                            "direction": "bidirectional",
                            "kind": "inout",
                        }
                    )
                    edge_idx += 1

    return {
        "module": mod_name,
        "nodes": nodes,
        "interface_bindings": dict(bindings),
        "edges": edges,
        "assigns": mod_data.get("assigns", []),
        "nets": mod_data["nets"],
        "unresolved_refs": mod_data["unresolved_refs"],
    }


def compute_canonical_digest(payload: dict[str, Any]) -> str:
    """仅计算四项必需结构字段的摘要，排除工具版本、路径和解析警告。"""
    structure = {
        key: payload[key]
        for key in ("schema_version", "top_module", "modules", "scopes")
    }
    canonical = json.dumps(
        structure, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(canonical).hexdigest()


def build_ir_raw(
    inputs: list[str],
    top_override: str | None = None,
    verilator_bin: str = "verilator",
    incdirs=(),
    defines=(),
    snapshot_root=None,
) -> dict[str, Any]:
    """执行完整解析流程并返回 ir_raw 字典。"""
    resolved = tools.executable(verilator_bin)
    if resolved is None:
        raise RuntimeError(f"未找到 Verilator 可执行文件：{verilator_bin}")

    verilator_bin = resolved
    if snapshot_root is not None:
        snapshot_root = Path(snapshot_root).resolve()
        require_inside(snapshot_root, [*inputs, *incdirs])
        source_key, _ = snapshot(snapshot_root)
    files = list(dict.fromkeys(collect_files(inputs)))
    # 显式目录优先，随后按稳定顺序搜索源文件和头文件目录。
    search = [Path(d).resolve() for d in incdirs]
    for directory in search:
        if not directory.is_dir():
            raise ValueError(f"包含目录不存在：{directory}")
    search.extend(f.parent for f in files)
    for directory in map(Path, inputs):
        if directory.is_dir():
            search.extend(
                sorted(
                    p.parent.resolve()
                    for p in directory.rglob("*")
                    if p.suffix.lower() in {".vh", ".svh"}
                )
            )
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
        if snapshot(snapshot_root)[0] != source_key:
            raise ValueError("解析期间 RTL 快照发生变化，请重新解析")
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

    annotate_timing(modules_by_name)
    # 叶模块也可能有本地逻辑。摘要只引用所需字段，详细记录留在作用域。
    scopes = {
        name: derive_scope(data, modules_by_name, warnings)
        for name, data in modules_by_name.items()
    }
    clean_modules = {
        name: {
            k: v
            for k, v in data.items()
            if k not in ("assigns", "nets", "unresolved_refs")
        }
        for name, data in modules_by_name.items()
    }

    ir_raw: dict[str, Any] = {
        "schema_version": "2.1",
        "parser": {
            "frontend": "verilator --json-only",
            "version": verilator_ver,
        },
        "config": {"defines": list(defines), "incdirs": list(map(str, incdirs))},
        "source_files": [f.relative_to(root).as_posix() for f in files],
        "top_module": top_module,
        "modules": clean_modules,
        "scopes": scopes,
        "parse_warnings": warnings,
    }
    ir_raw["raw_digest"] = compute_canonical_digest(ir_raw)
    if snapshot_root is not None:
        ir_raw["snapshot"] = snapshot_binding(
            ir_raw, source_key, root.relative_to(snapshot_root).as_posix()
        )
    return ir_raw


def brief(raw):
    modules, connections, hints = {}, {}, []
    clocks = set()

    def is_timing(scope, name, width):
        meta = raw["scopes"].get(scope, {}).get("nets", {}).get(name, {})
        role = meta.get("signal_role") or name_role(name)
        return width == 1 and role in ("clock", "reset")

    for name, mod in raw["modules"].items():
        ports = defaultdict(list)
        for port in mod["ports"]:
            ports[port["direction"]].append(port)
            if is_timing(name, port["name"], port["width_bits"]):
                clocks.add(port["name"])
        groups = {}
        for direction, items in ports.items():
            items.sort(key=lambda p: p["width_bits"] or 0, reverse=True)
            groups[direction] = {
                "count": len(items),
                "examples": {p["name"]: p["width_bits"] for p in items[:4]},
            }
        children, interfaces = Counter(), Counter()
        for inst in mod["instances"]:
            kind = raw["modules"].get(inst["module_type"], {}).get("kind")
            counts = interfaces if kind == "IFACE" else children
            counts[inst["orig_module_type"]] += 1

        modules[name] = {
            "type": mod["orig_name"],
            "ports": groups,
            "parameter_values": {
                p["name"]: p["value"] for p in mod["parameters"] if p.get("value")
            },
            "parameters": [p["name"] for p in mod["parameters"]],
            "children": dict(children),
            "interfaces": dict(interfaces),
            "interface_ports": mod["interface_ports"],
            "kind": mod["kind"],
        }
        for child, count in children.items():
            if count > 1:
                hints.append(f"{name}: {child} ×{count}")

    def endpoint(pin):
        if pin["kind"] == "boundary":
            return "boundary"
        return modules.get(pin["module"], {}).get("type", pin["module"])

    for scope, data in raw["scopes"].items():
        single = [
            net
            for net, pins in data["interface_bindings"].items()
            if len(pins) == 1 and pins[0]["kind"] == "instance"
        ]
        if single:
            hints.append(
                f"{scope} 有 {len(single)} 条接口仅见一个实例端点（如 {single[0]}），请核对本地逻辑、赋值及跨层连接。"
            )
        pairs = defaultdict(dict)
        sinks = defaultdict(set)
        for edge in data["edges"]:
            src, dst = endpoint(edge["from"]), endpoint(edge["to"])
            nets = pairs[src, dst, edge["direction"]]
            net = edge["net"]
            nets[net] = max(nets.get(net, 0), edge["width_bits"] or 0)
            if is_timing(scope, net, edge["width_bits"]):
                clocks.add(net)
            else:
                sinks[net].add(edge["to"]["instance"])
        connections[scope] = []
        for (src, dst, direction), nets in pairs.items():
            examples = sorted(
                nets, key=lambda n: (is_timing(scope, n, nets[n]), -nets[n])
            )[:3]
            connections[scope].append(
                {
                    "from": src,
                    "to": dst,
                    "direction": direction,
                    "signal_count": len(nets),
                    "examples": {n: nets[n] or None for n in examples},
                }
            )
        for net in sorted(sinks, key=lambda n: -len(sinks[n]))[:3]:
            if len(sinks[net]) >= 4:
                hints.append(f"{scope}: {net} → {len(sinks[net])} 个目标")
    if clocks:
        hints.append("可能省略的时钟/复位信号：" + ", ".join(sorted(clocks)[:12]))
    return {
        "top_module": raw["top_module"],
        **{
            k: raw[k]
            for k in ("analysis_level", "capabilities", "semantic_sources")
            if k in raw
        },
        "module_count": len(modules),
        "scope_count": len(connections),
        "parse_warnings": raw["parse_warnings"],
        "modules": modules,
        "connections_summary": connections,
        "interface_bindings": {
            name: scope["interface_bindings"]
            for name, scope in raw["scopes"].items()
            if scope["interface_bindings"]
        },
        "hints": hints,
    }


def markdown(data):
    def examples(items):
        return ", ".join(f"{k}[{w or '?'}]" for k, w in items.items())

    lines = [
        f"# {data['top_module']}",
        "",
        f"{data['module_count']} 个模块或接口，{data['scope_count']} 个作用域。方括号表示位宽，连接按同组线网名去重。",
        "",
        "## 模块",
        "",
    ]
    if "semantic_sources" in data:
        lines.append(
            "源码语义线索（未展开）：" + "、".join(data["semantic_sources"]["modules"])
        )
    for name, mod in data["modules"].items():
        parts = [f"`{name}`"]
        if mod["kind"] == "IFACE":
            parts.append("interface")
        if mod["parameters"]:
            parts.append(
                "参数 "
                + ", ".join(
                    f"{k}={mod['parameter_values'][k]}"
                    if k in mod["parameter_values"]
                    else k
                    for k in mod["parameters"]
                )
            )
        for direction, group in mod["ports"].items():
            parts.append(
                f"{direction} ×{group['count']} ({examples(group['examples'])})"
            )
        if mod["interface_ports"]:
            roles = Counter(
                (p["interface"]["type"], p["interface"]["modport"])
                for p in mod["interface_ports"].values()
            )
            parts.append(
                "接口端口 "
                + ", ".join(
                    f"{typ}.{role or '?'} ×{n}" for (typ, role), n in roles.items()
                )
            )
        if mod["interfaces"]:
            parts.append(
                "接口 " + ", ".join(f"{k} ×{v}" for k, v in mod["interfaces"].items())
            )
        if mod["children"]:
            parts.append(
                "子模块 " + ", ".join(f"{k} ×{v}" for k, v in mod["children"].items())
            )
        lines.append("- " + " · ".join(parts))
    for scope, groups in data["connections_summary"].items():
        if not groups:
            continue
        lines.extend(["", f"## {scope} 连接", ""])
        for group in groups:
            arrow = "→" if group["direction"] == "directed" else "↔"
            lines.append(
                f"- {group['from']} {arrow} {group['to']} ({group['signal_count']}) · "
                + examples(group["examples"])
            )
    other = []
    uncertain = Counter()
    ports = Counter()
    for msg in data["parse_warnings"]:
        match = re.match(
            r"作用域 '([^']+)' 中实例 '[^']+' 的端口 '([^']+)' (?:接口|方向未知)", msg
        )
        if match:
            uncertain[match[1]] += 1
            ports[match[2].split("[")[0]] += 1
        else:
            other.append(msg)
    if uncertain:
        other.append(
            f"端口连接未完全确认：{sum(uncertain.values())} 条，涉及 {len(uncertain)} 个作用域，顶层 {uncertain[data['top_module']]} 条。常见端口："
            + "、".join(k for k, _ in ports.most_common(5))
            + "。请查看 JSON 中的 parse_warnings。"
        )
    data = {**data, "parse_warnings": other}
    for title, key in [("提示", "hints"), ("解析警告", "parse_warnings")]:
        if data[key]:
            lines.extend(["", "## " + title, ""] + ["- " + w for w in data[key]])
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None, *, analyze=None) -> int:
    class Parser(argparse.ArgumentParser):
        def format_help(self):
            return super().format_help().replace("usage:", "用法：", 1)

        def error(self, message):
            self.exit(2, f"参数无效：{message}。请使用 --help 查看用法。\n")

    parser = Parser(
        add_help=False,
        usage="%(prog)s [选项] 源码路径 ...",
        description="基于 verilator --json-only 解析 Verilog/SystemVerilog 并生成 ir_raw.json",
    )
    if analyze:
        parser.description = "解析 Verilog/SV、VHDL、Scala HDL、Python HDL 和 BSV"
        parser.add_argument(
            "--backend",
            choices=["auto", "verilator", "pyslang", "static"],
            default="auto",
        )
    parser._positionals.title = "输入"
    parser._optionals.title = "选项"
    parser.add_argument("-h", "--help", action="help", help="显示帮助并退出")
    parser.add_argument(
        "-I",
        "--incdir",
        action="append",
        default=[],
        metavar="目录",
        help="额外头文件搜索路径，可重复",
    )
    parser.add_argument(
        "-D",
        "--define",
        action="append",
        default=[],
        metavar="宏名[=值]",
        help="预处理宏定义，可重复",
    )
    parser.add_argument(
        "-f",
        "--filelist",
        action="append",
        default=[],
        metavar="文件",
        help="读取 .f 文件列表（支持 +incdir+ / +define+ / -I / -D），可重复",
    )
    parser.add_argument("inputs", metavar="路径", nargs="*", help="HDL 文件或目录")
    parser.add_argument(
        "-o",
        "--output",
        metavar="文件",
        help="完整模式默认 ir_raw.json，概览默认标准输出",
    )
    parser.add_argument(
        "--top", default=None, metavar="模块", help="显式指定顶层模块名"
    )
    parser.add_argument(
        "--verilator",
        default="verilator",
        metavar="路径",
        help="Verilator 可执行文件路径（默认：verilator）",
    )
    parser.add_argument(
        "--from-ir", type=Path, help="从本次完整 IR 取摘要，不重复解析 RTL"
    )
    parser.add_argument(
        "--snapshot-root",
        type=Path,
        help="协作时记录独立 RTL 快照的版本，仅用于完整 IR",
    )
    parser.add_argument("--brief", action="store_true", help="按模块类型汇总端口与连接")
    parser.add_argument("--format", choices=["json", "md"], help="概览格式，默认 JSON")
    # 先取快照边界，避免为了展开 -f 而预先读取外部或嵌套的文件列表。
    tokens = sys.argv[1:] if argv is None else argv
    boundary = Parser(add_help=False, allow_abbrev=False)
    boundary.add_argument("--snapshot-root", type=Path)
    root = boundary.parse_known_args(tokens)[0].snapshot_root
    lists = set()
    try:
        args = parser.parse_intermixed_args(
            list(
                expand_lists(
                    tokens, lists, snapshot_root=root.resolve() if root else None
                )
            )
        )
    except (OSError, ValueError) as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    if args.snapshot_root is not None:
        root = args.snapshot_root.resolve()
        if args.from_ir or args.brief:
            parser.error("--snapshot-root 仅用于从 RTL 生成完整 IR")
        if Path(args.output or "ir_raw.json").resolve().is_relative_to(root):
            parser.error("请将 IR 输出到 RTL 快照之外")
        try:
            require_inside(root, lists)
        except ValueError as exc:
            parser.error(str(exc))
    if args.format == "md" and not args.brief:
        parser.error("Markdown 需要 --brief")
    if args.from_ir:
        if (
            not args.brief
            or args.inputs
            or lists
            or args.define
            or args.top
            or args.incdir
        ):
            parser.error("--from-ir 仅配合 --brief 使用，不能另传 RTL 或修改配置")
    elif not args.inputs:
        parser.error("需要至少一个源码路径或 -f 文件列表")

    try:
        if args.from_ir:
            ir_raw = json.loads(args.from_ir.read_text(encoding="utf-8"))
            if not isinstance(ir_raw, dict) or ir_raw.get("schema_version") not in (
                "2.0",
                "2.1",
            ):
                raise ValueError("请提供完整 IR，不支持已精简的摘要")
            data = brief(ir_raw)
        else:
            ir_raw = (
                analyze(args)
                if analyze
                else build_ir_raw(
                    args.inputs,
                    top_override=args.top,
                    verilator_bin=args.verilator,
                    incdirs=args.incdir,
                    defines=args.define,
                    snapshot_root=args.snapshot_root,
                )
            )
            if args.brief:
                data = brief(ir_raw)
    except Exception as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1

    try:
        if args.brief:
            fmt = args.format or (
                "md" if (args.output or "").lower().endswith(".md") else "json"
            )
            content = (
                markdown(data)
                if fmt == "md"
                else json.dumps(data, ensure_ascii=False) + "\n"
            )
            if not args.output:
                sys.stdout.write(content)
                return 0
        else:
            content = json.dumps(ir_raw, indent=2, ensure_ascii=False) + "\n"
        out_path = Path(args.output or "ir_raw.json")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        if out_path.exists():
            protected = (
                {args.from_ir}
                if args.from_ir
                else lists.union(
                    args.sources if analyze else collect_files(args.inputs)
                )
            )
            if out_path.suffix.lower() in {
                ".v",
                ".sv",
                ".vh",
                ".svh",
                ".f",
                ".vhd",
                ".vhdl",
                ".scala",
                ".py",
                ".bsv",
            } or any(out_path.samefile(f) for f in protected):
                raise OSError(f"拒绝覆盖源码或文件列表：{out_path}")
        with tempfile.TemporaryDirectory(dir=out_path.parent) as tmp:
            staged = Path(tmp) / "result"
            staged.write_text(content, encoding="utf-8")
            staged.replace(out_path)
    except OSError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 1
    if args.brief:
        return 0

    top_edges = len(ir_raw["scopes"].get(ir_raw["top_module"], {}).get("edges", []))
    print(
        f"已解析 {len(ir_raw['modules'])} 个模块、{len(ir_raw['scopes'])} 个作用域，"
        f"顶层模块={ir_raw['top_module']}（顶层边数={top_edges}），"
        f"摘要={ir_raw['raw_digest'][:19]}...。输出：{out_path}"
    )
    for w in ir_raw["parse_warnings"]:
        print(f"警告：{w}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
