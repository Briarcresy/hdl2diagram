"""在各自的 RTL 作用域内识别时钟与复位。颜色提示不改变电气连接。"""

from collections import defaultdict
import re


# 只匹配完整信号词及方向、极性、频率后缀，不匹配 clk_en、reset_done 等控制量。
_CLOCK = re.compile(
    r"(?:^|_)(?:[aiophrwfsmbgt]?clk|clock|sck|ck)"
    r"(?:_?\d+(?:_?[kmg]?hz)?)?(?:_?[np])?(?:_?[io])?$"
)
_RESET = re.compile(
    r"(?:^|_)(?:[aniophrwsmbg]?rst|[ans]?reset|presetn|por)"
    r"(?:_(?:sync|async))?(?:_?[nb])?(?:_?[io])?$"
)


def name_role(name):
    leaf = name.rsplit(".", 1)[-1]
    token = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", leaf).lower()
    if _CLOCK.search(token):
        return "clock"
    if _RESET.search(token):
        return "reset"
    return None


def annotate_timing(modules):
    """从子模块到父模块传递证据，避免同类型的不同实例互相污染。"""
    done = set()

    def visit(key):
        if key in done or key not in modules:
            return
        done.add(key)
        mod = modules[key]
        nets = mod["nets"]
        scalar = {name for name, meta in nets.items() if meta["width_bits"] == 1}
        evidence = defaultdict(set)
        aliases = defaultdict(set)
        for name in scalar:
            role = name_role(name)
            if role:
                evidence[name].add((1, role))

        for a in mod["assigns"]:
            # 单比特反相只传递信号用途，电气网络与表达式仍分开保留。
            inverted = (
                a.get("op") in ("NOT", "LOGNOT")
                and len(a["rhs_refs"]) == 1
                and a["raw_expr"][1:] == a["rhs_refs"][0]
                and a["lhs_expr"] == a["lhs"]
            )
            if (a["kind"] == "alias" or inverted) and a["lhs"] in scalar:
                src = a["rhs_refs"][0]
                if src in scalar:
                    aliases[src].add(a["lhs"])
                    aliases[a["lhs"]].add(src)
            for name, role in a.get("event_roles", {}).items():
                if name in scalar:
                    evidence[name].add((2, role))

        for inst in mod["instances"]:
            child = inst["module_type"]
            visit(child)
            fields = modules.get(child, {}).get("nets", {})
            for pin in inst["pins"]:
                wire = pin["raw_expr"]
                if pin["kind"] != "net" or wire not in scalar:
                    continue
                formal = fields.get(pin["port"], {})
                if formal.get("signal_role"):
                    evidence[wire].add((formal["role_strength"], formal["signal_role"]))

        while scalar:
            active = [scalar.pop()]
            group = set()
            facts = set()
            while active:
                wire = active.pop()
                group.add(wire)
                facts.update(evidence[wire])
                for nxt in aliases[wire]:
                    if nxt in scalar:
                        scalar.remove(nxt)
                        active.append(nxt)
            if not facts:
                continue
            strength = max(level for level, _ in facts)
            roles = {role for level, role in facts if level == strength}
            choice = roles.pop() if len(roles) == 1 else "single"
            for wire in group:
                nets[wire].update(signal_role=choice, role_strength=strength)

    for key in modules:
        visit(key)
