from __future__ import annotations

import os
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

from .bsv import parse_bsv_file
from .python_hdl import parse_python_hdl_file
from .scala import extract_scala_instances_and_edges, parse_scala_file, spinal_configs
from .verilog import parse_verilog_file
from .vhdl import parse_vhdl_file

TEST_DIR_NAMES = {"testing", "test", "tests", "tb", "testbench", "sim", "verification"}
TEST_FILE_RE = re.compile(
    r"(?:^test_|_test\.|_tb\.|sim\.scala$|spec\.scala$|golden)", re.I
)


def derive_fallback_scope(
    mod: dict[str, Any], modules_by_name: dict[str, dict[str, Any]]
) -> dict[str, Any]:
    edges: list[dict[str, Any]] = []
    seen_edges: set[tuple[str, str, str, str]] = set()
    port_map = {p["name"]: p for p in mod["ports"]}
    inst_map = {inst["instance_name"]: inst for inst in mod["instances"]}

    def _add_edge(
        src_kind,
        src_inst,
        src_mod,
        dst_kind,
        dst_inst,
        dst_mod,
        net,
        width=None,
        direction="directed",
    ):
        key = (src_inst, dst_inst, net, direction)
        if key in seen_edges or src_inst == dst_inst:
            return
        seen_edges.add(key)
        edges.append(
            {
                "from": {"kind": src_kind, "instance": src_inst, "module": src_mod},
                "to": {"kind": dst_kind, "instance": dst_inst, "module": dst_mod},
                "direction": direction,
                "net": net,
                "width_bits": width,
            }
        )

    if mod["lang"] in ("verilog", "vhdl"):
        # 按共享线网将 boundary 和各子实例关联起来
        net_users: dict[str, list[tuple[str, str, str, str]]] = defaultdict(list)
        for pname, pinfo in port_map.items():
            net_users[pname].append(
                ("boundary", "boundary", mod["name"], pinfo["direction"])
            )
        for inst in mod["instances"]:
            child = modules_by_name.get(inst["module_type"])
            child_ports = (
                {p["name"]: p["direction"] for p in child["ports"]} if child else {}
            )
            for conn in inst.get("connections", []):
                pdir = child_ports.get(conn["pin"], "unknown")
                for sig in conn["signals"]:
                    net_users[sig].append(
                        ("instance", inst["instance_name"], inst["module_type"], pdir)
                    )
        for net, users in net_users.items():
            if len(users) < 2:
                continue
            width = port_map[net]["width_bits"] if net in port_map else None
            drivers = [
                u
                for u in users
                if (u[0] == "boundary" and u[3] == "input")
                or (u[0] == "instance" and u[3] == "output")
            ]
            sinks = [
                u
                for u in users
                if (u[0] == "boundary" and u[3] == "output")
                or (u[0] == "instance" and u[3] == "input")
            ]
            if drivers and sinks:
                for d in drivers:
                    for s in sinks:
                        _add_edge(
                            d[0], d[1], d[2], s[0], s[1], s[2], net, width, "directed"
                        )
            else:
                # 方向未知时以第一项为中心连无向/双向边
                u0 = users[0]
                for u1 in users[1:]:
                    _add_edge(
                        u0[0],
                        u0[1],
                        u0[2],
                        u1[0],
                        u1[1],
                        u1[2],
                        net,
                        width,
                        "undirected",
                    )
    else:
        # SpinalHDL / Chisel: 解析 `lhs := rhs` 与 `a <> b`
        body = mod["raw_body"]
        # 构造实例名匹配正则
        if inst_map:
            inst_names_alt = "|".join(
                re.escape(k) for k in sorted(inst_map, key=len, reverse=True)
            )
            # 识别形如 Foo(i)(j).io.bar 或 Foo.io.bar 或 io.bar
            ref_re = re.compile(
                rf"\b(io|{inst_names_alt})(?:\s*\([^)]*\))*\s*(?:\.io)?\.([A-Za-z_][A-Za-z0-9_]*)"
            )
            for line in body.splitlines():
                op = None
                if ":=" in line:
                    op = ":="
                elif "<>" in line:
                    op = "<>"
                if not op:
                    continue
                lhs, rhs = line.split(op, 1)
                lhs_refs = ref_re.findall(lhs)
                rhs_refs = ref_re.findall(rhs)
                if not lhs_refs or not rhs_refs:
                    continue
                l_obj, l_sig = lhs_refs[0]
                for r_obj, r_sig in rhs_refs:
                    if l_obj == r_obj:
                        continue
                    src_kind = "boundary" if r_obj == "io" else "instance"
                    src_mod = (
                        mod["name"] if r_obj == "io" else inst_map[r_obj]["module_type"]
                    )
                    src_inst = "boundary" if r_obj == "io" else r_obj
                    dst_kind = "boundary" if l_obj == "io" else "instance"
                    dst_mod = (
                        mod["name"] if l_obj == "io" else inst_map[l_obj]["module_type"]
                    )
                    dst_inst = "boundary" if l_obj == "io" else l_obj
                    net_name = r_sig if r_obj == "io" else l_sig
                    width = (
                        port_map[net_name]["width_bits"]
                        if net_name in port_map
                        else None
                    )
                    direction = "undirected" if op == "<>" else "directed"
                    _add_edge(
                        src_kind,
                        src_inst,
                        src_mod,
                        dst_kind,
                        dst_inst,
                        dst_mod,
                        net_name,
                        width,
                        direction,
                    )

    return {"edges": edges}


def build_ir_fallback(
    files: list[Path],
    top_override: str | None = None,
    extra_warnings: list[str] | None = None,
) -> dict[str, Any]:
    warnings: list[str] = list(extra_warnings or [])
    if len(files) == 1:
        root = files[0].parent
    else:
        root = Path(os.path.commonpath([str(f) for f in files]))

    configs = []
    parsed_modules: list[dict[str, Any]] = []
    skipped_tests: list[str] = []
    langs_seen: set[str] = set()

    # 若传入多个文件（通常来自目录扫描），自动过滤明显的测试台文件
    filter_tests = len(files) > 1
    for f in files:
        rel = f.relative_to(root).as_posix()
        parts_lower = {p.lower() for p in f.relative_to(root).parts[:-1]}
        if filter_tests and (
            parts_lower & TEST_DIR_NAMES or TEST_FILE_RE.search(f.name)
        ):
            skipped_tests.append(rel)
            continue
        ext = f.suffix.lower()
        if ext in (".v", ".sv"):
            mods = parse_verilog_file(f, rel)
            if mods:
                langs_seen.add("verilog")
                parsed_modules.extend(mods)
        elif ext == ".scala":
            mods = parse_scala_file(f, rel)
            configs.extend(
                spinal_configs(f.read_text(encoding="utf-8", errors="ignore"), rel)
            )
            for m in mods:
                langs_seen.add(m["lang"])
            parsed_modules.extend(mods)
        elif ext in (".vhd", ".vhdl"):
            mods = parse_vhdl_file(f, rel)
            if mods:
                langs_seen.add("vhdl")
                parsed_modules.extend(mods)
        elif ext == ".py":
            mods = parse_python_hdl_file(f, rel)
            for m in mods:
                langs_seen.add(m["lang"])
            parsed_modules.extend(mods)
        elif ext == ".bsv":
            mods = parse_bsv_file(f, rel)
            if mods:
                langs_seen.add("bsv")
                parsed_modules.extend(mods)

    if skipped_tests:
        warnings.append(
            f"已自动跳过 {len(skipped_tests)} 个测试/仿真文件（如需解析请直接指定单文件）"
        )

    if not parsed_modules:
        raise ValueError(
            "未能从输入文件中解析出任何 Verilog/SV/SpinalHDL/Chisel/VHDL/Amaranth/MyHDL/BSV 模块。"
        )

    modules_by_name: dict[str, dict[str, Any]] = {}
    for m in parsed_modules:
        # 若 SpinalHDL BlackBox 与底层 Verilog 模块同名，合并保留 Verilog 内部结构同时标注黑盒桥接
        if m["name"] in modules_by_name:
            warnings.append(f"存在同名定义 {m['name']}，请核实来源和实际配置")
            existing = modules_by_name[m["name"]]
            if existing["lang"] == "verilog" and m["lang"] != "verilog":
                continue
            if m["lang"] == "verilog" and existing["lang"] != "verilog":
                modules_by_name[m["name"]] = m
                continue
        modules_by_name[m["name"]] = m

    for config in configs:
        target = modules_by_name.get(config["target"])
        if target and target["lang"] == "spinal":
            target["source_hints"].setdefault("config_candidates", []).append(config)

    known_names = set(modules_by_name.keys())

    # 第二遍：提取 Scala 模块的子实例（此时已知所有 Scala + Verilog 模块名）
    for m in modules_by_name.values():
        if m["lang"] in ("spinal", "chisel"):
            m["instances"] = extract_scala_instances_and_edges(m, known_names)

    # 推导顶层模块
    referenced: set[str] = set()
    for m in modules_by_name.values():
        for inst in m["instances"]:
            referenced.add(inst["module_type"])

    unreferenced = [name for name in modules_by_name if name not in referenced]
    # 优先选有子模块的未引用模块作为顶层候选
    top_candidates = [
        n for n in unreferenced if modules_by_name[n]["instances"]
    ] or unreferenced

    if top_override:
        if top_override not in modules_by_name:
            raise ValueError(
                f"指定的顶层模块 '{top_override}' 不存在于解析结果中。可用模块：{sorted(modules_by_name)}"
            )
        top_module = top_override
    else:
        if len(top_candidates) == 1:
            top_module = top_candidates[0]
        elif len(top_candidates) > 1:
            # 选择子模块最多、端口最丰富的模块作为默认顶层，并给出提示警告
            top_candidates.sort(
                key=lambda n: (
                    len(modules_by_name[n]["instances"]),
                    len(modules_by_name[n]["ports"]),
                ),
                reverse=True,
            )
            top_module = top_candidates[0]
            warnings.append(
                f"检测到多个候选顶层模块 {top_candidates}，默认选中 '{top_module}'（可用 --top 显式指定）"
            )
        else:
            top_module = next(iter(modules_by_name.keys()))

    # 生成作用域连接
    scopes: dict[str, dict[str, Any]] = {}
    for m_name, m_data in modules_by_name.items():
        if m_name == top_module or m_data["instances"]:
            scopes[m_name] = derive_fallback_scope(m_data, modules_by_name)

    top = modules_by_name[top_module]
    if top.get("source_hints"):
        warnings.append(
            "Stage 和 Plugin 仅为配置候选，须回查生成入口，不代表已启用的硬件或连接。"
        )
    if not scopes[top_module]["edges"]:
        if top["instances"]:
            warnings.append("已识别候选实例，但未提取顶层连线，需核对端口绑定。")
        elif re.search(
            r"\bport\s+map\s*\(|\bModule\s*\(\s*new\b", top["raw_body"], re.I
        ):
            warnings.append("发现实例化语句但未识别出实例，结构摘要可能不完整。")
        else:
            warnings.append("未提取顶层实例或连线，不能据此判定为叶模块。")

    clean_modules = {
        k: {
            "name": v["name"],
            "orig_name": v["orig_name"],
            "lang": v["lang"],
            "level": 0 if k == top_module else 1,
            "loc": v["loc"],
            "parameters": v["parameters"],
            "ports": v["ports"],
            **({"source_hints": v["source_hints"]} if v.get("source_hints") else {}),
            "instances": [
                {
                    "instance_name": i["instance_name"],
                    "module_type": i["module_type"],
                    "orig_module_type": i["orig_module_type"],
                    **({"count_hint": i["count_hint"]} if i.get("count_hint") else {}),
                }
                for i in v["instances"]
            ],
        }
        for k, v in modules_by_name.items()
    }

    frontend_desc = "python-fallback (" + "+".join(sorted(langs_seen)) + ")"
    ir_raw: dict[str, Any] = {
        "schema_version": "2.0",
        "parser": {
            "frontend": frontend_desc,
            "version": "1.0",
        },
        "source_files": [f.relative_to(root).as_posix() for f in files],
        "top_module": top_module,
        "modules": clean_modules,
        "scopes": scopes,
        "parse_warnings": warnings,
    }
    return ir_raw
