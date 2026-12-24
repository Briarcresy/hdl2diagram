from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from typing import Any

from ..ir.timing import annotate_timing, name_role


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


def build_elaborated(
    modules_by_name,
    top_module,
    warnings,
    *,
    frontend,
    version,
    defines,
    incdirs,
    files,
    root,
):
    """两种编译前端共用相同的时序标注、作用域推导和 IR 结构。"""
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

    return {
        "schema_version": "2.1",
        "parser": {
            "frontend": frontend,
            "version": version,
        },
        "config": {"defines": list(defines), "incdirs": list(map(str, incdirs))},
        "source_files": [f.relative_to(root).as_posix() for f in files],
        "top_module": top_module,
        "modules": clean_modules,
        "scopes": scopes,
        "parse_warnings": warnings,
    }
