"""设计图的图例与配色。图元和图例共用同一套符号。"""

from .layout import signal_kind


PALETTE = {
    "instance": ("#e3effc", "#225b98"),
    "boundary": ("#eff3f7", "#425b71"),
    "interface": ("#efedff", "#55459c"),
    "logic": ("#e6f6f2", "#106b62"),
}
SIGNALS = {
    "bus": "#135eaa",
    "single": "#586e86",
    "clock": "#00776f",
    "reset": "#b44c24",
}
PORTS = {"const": "#7951a7", "nc": "#6b7280", "pending": "#ad5011"}
MARKS = {
    "const": "1'b0",
    "nc": "NC",
    "pending": "?",
    "io": "↔",
    "flow": "▶",
    "net": "W#",
}
GROUPS = {
    "Blocks": {
        "instance": "Module instance",
        "boundary": "Scope boundary",
        "logic": "Local logic",
        "interface": "Interface",
    },
    "Signals": {
        "bus": "Bus / array",
        "single": "1-bit signal",
        "clock": "Clock",
        "reset": "Reset",
    },
    "Ports": {
        "const": "Constant",
        "nc": "Unconnected",
        "pending": "Check RTL",
        "io": "Bidirectional",
    },
    "Wiring": {
        "flow": "Signal flow",
        "junction": "Junction",
        "crossing": "No connection",
        "net": "Net ID",
    },
}
PAGES = "p.#  Child sheet     W# → p.#  Net continues on listed sheets"


def pin_color(pin):
    if pin.get("pending") or pin["kind"] == "unknown":
        return PORTS["pending"]
    return PORTS.get(pin["kind"]) or SIGNALS[signal_kind(pin)]


def line_width(kind):
    return 2.5 if kind == "bus" else 1.55


def chinese_labels(view):
    """仅翻译绘图说明，按图元 ID 定位，避免改动同名 RTL 标识符。"""
    count = sum(n["kind"] == "instance" for n in view["nodes"])
    labels = {
        "section": "RTL   /   模块互联",
        "count": f"实例  {count}   /   网络  {len(view['nets'])}",
        "empty": "无端口或子实例",
        "cross-title": "跨页网络   /   端口详见 index.md",
        "legend-blocks": "模块",
        "legend-signals": "信号",
        "legend-ports": "端口",
        "legend-wiring": "连线",
        "key-instance": "模块实例",
        "key-boundary": "作用域边界",
        "key-logic": "局部逻辑",
        "key-interface": "接口",
        "key-bus": "总线或数组",
        "key-single": "单比特信号",
        "key-clock": "时钟",
        "key-reset": "复位",
        "key-const": "常量",
        "key-nc": "未连接",
        "key-pending": "待核实",
        "key-io": "双向",
        "key-flow": "信号方向",
        "key-junction": "连接点",
        "key-crossing": "交叉不连接",
        "key-net": "网络编号",
        "key-pages": "p.#  子图页码     W# → p.#  网络延续至所列页面",
    }
    if view["issues"]:
        labels["source"] = f"待核实  {len(view['issues'])}"
    directions = {
        "Input": "输入",
        "Output": "输出",
        "Inout": "双向",
        "Interface": "接口",
    }
    logic = {
        "assign": "连续赋值",
        "constant": "常量",
        "combinational": "组合逻辑",
        "clocked": "时序逻辑",
        "latch": "锁存器",
        "unresolved": "待核实",
    }
    for node in view["nodes"]:
        if node["kind"] == "boundary" and node["type"] in directions:
            labels["type-" + node["id"]] = directions[node["type"]]
        if node["kind"] == "logic" and node["name"] in logic:
            labels["name-" + node["id"]] = logic[node["name"]]
    return labels
