from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from .common import (
    delimited,
    find_matching_delim,
    safe_eval_int,
    split_top_level,
    strip_comments,
)


def detect_scala_hdl_lang(text: str) -> str | None:
    if re.search(r"\bimport\s+spinal\.core\b", text):
        return "spinal"
    if re.search(r"\bimport\s+chisel3\b", text):
        return "chisel"
    if (
        re.search(r"\bextends\s+(?:Component|BlackBox)\b", text)
        and "new Bundle" in text
    ):
        return "spinal"
    if re.search(r"\bextends\s+(?:Module|RawModule|MultiIOModule)\b", text):
        return "chisel"
    return None


def estimate_scala_width(type_expr: str, env: dict[str, int]) -> int | None:
    t = type_expr.strip()
    if re.search(r"\bBool\s*\(\s*\)", t):
        return 1
    # SpinalHDL: Bits(16 bits) / UInt(TotalWidth bits) / SInt(W bits)
    m = re.search(r"\b(?:Bits|UInt|SInt)\s*\(\s*([^)]+?)\s+bits\s*\)", t)
    if m:
        return safe_eval_int(m.group(1), env)
    # Chisel: UInt(16.W) / SInt(W.W) / Bits((E + M + 1).W)
    m = re.search(r"\b(?:UInt|SInt|Bits)\s*\(\s*\(?([^)]+?)\)?\.W\s*\)", t)
    if m:
        return safe_eval_int(m.group(1), env)
    return None


def parse_scala_ports(
    body: str, lang: str, env: dict[str, int]
) -> list[dict[str, Any]]:
    ports: list[dict[str, Any]] = []
    seen: set[str] = set()

    # 1. 查找 io = new Bundle { ... } 或 io = IO(new Bundle { ... })
    bundle_re = re.compile(r"\bval\s+io\s*=\s*(?:IO\s*\(\s*)?new\s+Bundle\s*\{")
    for bm in bundle_re.finditer(body):
        brace_open = bm.end() - 1
        brace_close = find_matching_delim(body, brace_open, "{", "}")
        if brace_close == -1:
            continue
        bundle_body = body[brace_open + 1 : brace_close]
        for line in bundle_body.splitlines():
            line_s = line.strip()
            if not line_s.startswith("val "):
                continue
            if lang == "spinal":
                pm = re.match(
                    r"val\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(in|out|master|slave)\s+(.+)",
                    line_s,
                )
                if pm:
                    pname = pm.group(1)
                    raw_dir = pm.group(2)
                    direction = "input" if raw_dir in ("in", "slave") else "output"
                    texpr = pm.group(3)
                    if pname not in seen:
                        seen.add(pname)
                        ports.append(
                            {
                                "name": pname,
                                "direction": direction,
                                "width_bits": estimate_scala_width(texpr, env),
                            }
                        )
            else:
                pm = re.match(
                    r"val\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(Input|Output|Flipped)\s*\((.+)\)",
                    line_s,
                )
                if pm:
                    pname = pm.group(1)
                    raw_dir = pm.group(2)
                    direction = "input" if raw_dir in ("Input", "Flipped") else "output"
                    texpr = pm.group(3)
                    if pname not in seen:
                        seen.add(pname)
                        ports.append(
                            {
                                "name": pname,
                                "direction": direction,
                                "width_bits": estimate_scala_width(texpr, env),
                            }
                        )

    # 2. Chisel 顶层独立 IO(...) 端口: val foo = IO(Input(UInt(32.W)))
    if lang == "chisel":
        for pm in re.finditer(
            r"\bval\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*IO\s*\(\s*(Input|Output|Flipped)\s*\(([^)]+(?:\([^)]*\))?)\)\s*\)",
            body,
        ):
            pname = pm.group(1)
            raw_dir = pm.group(2)
            direction = "input" if raw_dir in ("Input", "Flipped") else "output"
            texpr = pm.group(3)
            if pname not in seen:
                seen.add(pname)
                ports.append(
                    {
                        "name": pname,
                        "direction": direction,
                        "width_bits": estimate_scala_width(texpr, env),
                    }
                )
    return ports


def parse_scala_file(path: Path, rel_path: str) -> list[dict[str, Any]]:
    raw_text = path.read_text(encoding="utf-8", errors="ignore")
    text = strip_comments(raw_text)
    lang = detect_scala_hdl_lang(text)
    if not lang:
        return []

    modules: list[dict[str, Any]] = []
    cls_re = re.compile(r"\bclass\s+(\w+)\s*")
    parent = re.compile(r"extends\s+(?:\w+\.)*(\w+)\b")
    pos = 0
    while cm := cls_re.search(text, pos):
        cname = cm.group(1)
        pos = cm.end()
        if types := delimited(text, pos, "["):
            pos = types[1]
        groups = []
        while group := delimited(text, pos, "("):
            args, pos = group
            groups.append(re.sub(r"^\s*implicit\s+", "", args))
        param_str = ",".join(groups)
        base = parent.match(text, pos)
        if not base:
            continue
        base_cls = base.group(1)
        # 无类体的声明不能吞掉下一条 class/object 的定义。
        header = re.search(r"\{|;|\b(?:class|object|trait)\b", text[base.end() :])
        if not header or header.group() != "{":
            continue
        brace_open = base.end() + header.start()
        brace_close = find_matching_delim(text, brace_open, "{", "}")
        if brace_close == -1:
            continue
        body = text[brace_open + 1 : brace_close]
        pos = brace_close + 1

        # 过滤非硬件类（如纯 Bundle/App/Config）
        if base_cls in (
            "Bundle",
            "App",
            "AnyRef",
            "Exception",
            "Plugin",
        ) or base_cls.endswith("Plugin"):
            continue

        # 构造参数与局部 val 常量
        param_env: dict[str, int] = {}
        parameters: list[dict[str, Any]] = []
        for raw_p in split_top_level(param_str, ","):
            pm = re.match(
                r"(?:val\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*:\s*([^=]+?)(?:\s*=\s*(.+))?$",
                raw_p,
            )
            if pm:
                pname = pm.group(1)
                default = pm.group(3).strip() if pm.group(3) else None
                if default:
                    val = safe_eval_int(default, param_env)
                    if val is not None:
                        param_env[pname] = val
                parameters.append({"name": pname, "default": default})

        # 提取局部 val 整数推导（如 val TotalWidth = 1 + ExpoWidth + MantWidth）
        for vm in re.finditer(
            r"\bval\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*([^\n;]+)", body
        ):
            vname, vexpr = vm.group(1), vm.group(2).strip()
            if vname not in param_env:
                val = safe_eval_int(vexpr, param_env)
                if val is not None:
                    param_env[vname] = val

        hints = {}
        if lang == "spinal":
            stages = re.findall(
                r"(?m)^\s*val\s+(\w+)\s*=\s*(?:ifGen\s*\([^;\n]*?\)\s*\(\s*)?(?:newStage\s*\(|new\s+Stage\b)",
                body,
            )
            if stages:
                hints["stage_candidates"] = stages
        ports = parse_scala_ports(body, lang, param_env)

        # BlackBox RTL 路径追踪
        bb_rtl = None
        bb_m = re.search(
            r'(?:addRTLPath|addResource|addPath)\s*\(\s*s?"([^"]+)"\s*\)', body
        )
        if bb_m:
            bb_rtl = bb_m.group(1)

        modules.append(
            {
                "name": cname,
                "orig_name": cname,
                "lang": lang,
                "base_class": base_cls,
                "source_hints": hints,
                "loc": rel_path,
                "parameters": parameters,
                "ports": ports,
                "instances": [],
                "raw_body": body,
                "blackbox_rtl": bb_rtl,
            }
        )
    return modules


def extract_scala_instances_and_edges(
    mod: dict[str, Any], known_modules: set[str]
) -> list[dict[str, Any]]:
    """根据项目内已识别的模块名，从 Scala 模块体中提取子模块例化与生成器倍数。"""
    body = mod["raw_body"]
    self_name = mod["name"]
    instances: list[dict[str, Any]] = []
    seen_insts: set[tuple[str, str]] = set()

    # 匹配 val InstName = ... 块，检查是否包含 List.tabulate / (0 until N).map / Seq.fill / Vec.fill
    # 先按顶层 val 声明拆分
    val_re = re.compile(r"\bval\s+(\w+)\s*(?::[^=;\n]+)?=\s*")
    val_matches = list(val_re.finditer(body))

    def _detect_mult(snippet: str) -> str | None:
        m = re.search(
            r"(?:List|Seq|Array)\.tabulate\s*\(\s*([^,)]+)\s*,\s*([^)]+)\s*\)", snippet
        )
        if m:
            return f"{m.group(1).strip()}×{m.group(2).strip()}"
        m = re.search(r"(?:Seq|Vec|Array)\.fill\s*\(\s*([^)]+)\s*\)", snippet)
        if m:
            return m.group(1).strip()
        ranges = re.findall(r"\(\s*0\s+until\s+([^)]+)\s*\)\.map", snippet)
        if ranges:
            return "×".join(r.strip() for r in ranges)
        return None

    for idx, vm in enumerate(val_matches):
        iname = vm.group(1)
        if iname == "io":
            continue
        start = vm.end()
        end = val_matches[idx + 1].start() if idx + 1 < len(val_matches) else len(body)
        # 限制扫描窗口避免跨到无关语句
        snippet = body[start : min(end, start + 600)]
        # 查找已知模块名调用：Module(new Mod(...)) / new Mod(...) / Mod(...)
        for cand in sorted(known_modules, key=len, reverse=True):
            if cand == self_name:
                continue
            if re.search(
                rf"(?:\bnew\s+|\bModule\s*\(\s*new\s+|\b){re.escape(cand)}\s*\(",
                snippet,
            ):
                key = (iname, cand)
                if key not in seen_insts:
                    seen_insts.add(key)
                    mult = _detect_mult(snippet)
                    instances.append(
                        {
                            "instance_name": iname,
                            "module_type": cand,
                            "orig_module_type": cand,
                            "count_hint": mult,
                            "connections": [],
                        }
                    )
                break

    # 额外补充：若 BlackBox 指向了一个已解析的 Verilog 模块（且不同名），建立隐式子实例关联
    bb_rtl = mod.get("blackbox_rtl")
    if bb_rtl:
        bb_stem = Path(bb_rtl).stem
        if bb_stem in known_modules and bb_stem != self_name:
            if not any(i["module_type"] == bb_stem for i in instances):
                instances.append(
                    {
                        "instance_name": f"bb_{bb_stem}",
                        "module_type": bb_stem,
                        "orig_module_type": bb_stem,
                        "count_hint": None,
                        "connections": [],
                    }
                )

    return instances


def spinal_configs(text: str, loc: str) -> list[dict[str, Any]]:
    """按配置构造调用记录源码线索，不推断哪个入口实际被执行。"""
    code = re.sub(r'"(?:\\.|[^"\\])*"', '""', strip_comments(text))
    configs = []
    for m in re.finditer(r"\b(\w+)Config\s*\(", code):
        group = delimited(code, m.end() - 1, "(")
        if not group:
            continue
        plugins = re.findall(r"\bnew\s+(?:\w+\.)*(\w+Plugin)\b", group[0])
        if plugins:
            configs.append(dict(target=m.group(1), loc=loc, plugins=plugins))
    return configs
