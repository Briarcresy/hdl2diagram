"""设计图的图例与配色。图元和图例共用同一套符号。"""

if __package__:
    from .design_layout import signal_kind
else:
    from design_layout import signal_kind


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
