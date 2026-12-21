#!/usr/bin/env python3
"""Generate publication-grade SVG architecture diagram for MAGIA magia_cv32e40px_wrap."""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1450, 865
FONT = "'Inter', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', Consolas, 'Liberation Mono', monospace"


def rect(x, y, w, h, fill, stroke="none", sw=1.2, rx=6, dash=None, opacity=None, shadow=False):
    out = []
    if shadow:
        out.append(
            f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="#0F172A" fill-opacity="0.06"/>'
        )
    attrs = [
        f'x="{x}"',
        f'y="{y}"',
        f'width="{w}"',
        f'height="{h}"',
        f'rx="{rx}"',
        f'fill="{fill}"',
    ]
    if stroke != "none":
        attrs.append(f'stroke="{stroke}"')
        attrs.append(f'stroke-width="{sw}"')
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if opacity is not None:
        attrs.append(f'fill-opacity="{opacity}"')
    out.append(f"<rect {' '.join(attrs)}/>")
    return "\n".join(out)


def text(x, y, lines, size=12, weight="600", fill="#0F172A", anchor="middle", line_gap=14.5, mono=False):
    ff = MONO if mono else FONT
    if isinstance(lines, str):
        return (
            f'<text x="{x}" y="{y}" font-family="{ff}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">'
            f"{escape(lines)}</text>"
        )
    tspans = []
    for idx, ln in enumerate(lines):
        dy = "0" if idx == 0 else str(line_gap)
        tspans.append(f'<tspan x="{x}" dy="{dy}">{escape(ln)}</tspan>')
    return (
        f'<text x="{x}" y="{y}" font-family="{ff}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">'
        f"{''.join(tspans)}</text>"
    )


def pill_label(x, y, label, w=None, h=16, bg="#FFFFFF", fg="#1E293B", border="none", size=9.5, weight="600", mono=False):
    if w is None:
        w = max(28, int(len(label) * size * 0.60 + 10))
    rx = h / 2
    out = [
        rect(x - w / 2, y - h / 2, w, h, fill=bg, stroke=border, sw=0.9, rx=rx, opacity=0.95),
        text(x, y + size * 0.35, label, size=size, weight=weight, fill=fg, anchor="middle", mono=mono),
    ]
    return "\n".join(out)


def dot(cx, cy, color="#1E293B", r=2.6):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'


def op_circle(cx, cy, sym, r=12, fill="#FFFFFF", stroke="#2B5B84", sw=1.4, size=10.5):
    return "\n".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>',
        text(cx, cy + size * 0.35, sym, size=size, weight="700", fill="#0F172A", anchor="middle", mono=True),
    ])


def fifo_glyph(x, y, w=52, h=15, slots=4, stroke="#467A59", fill="#FFFFFF"):
    out = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.1, rx=2)]
    step = w / slots
    for i in range(1, slots):
        lx = x + i * step
        out.append(
            f'<line x1="{lx:.1f}" y1="{y + 2}" x2="{lx:.1f}" y2="{y + h - 2}" '
            f'stroke="{stroke}" stroke-width="0.95"/>'
        )
    return "\n".join(out)


def regfile_banks_glyph(x, y, w=108, rows=4, stroke="#467A59"):
    out = []
    rh = 7
    gap = 3
    for i in range(rows):
        ry = y + i * (rh + gap)
        fill = "#DCF0D5" if i % 2 == 0 else "#FFFFFF"
        out.append(rect(x, ry, w, rh, fill=fill, stroke=stroke, sw=0.85, rx=1.5))
    return "\n".join(out)


def mux_trap(x, y, w, h, inset=8, fill="#FFFFFF", stroke="#3B6E9C", label="MUX", size=9.5):
    pts = f"{x},{y} {x + w},{y + inset} {x + w},{y + h - inset} {x},{y + h}"
    out = [
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.35" stroke-linejoin="round"/>'
    ]
    if label:
        out.append(text(x + w * 0.48, y + h / 2 + size * 0.35, label, size=size, weight="700", fill="#1E293B"))
    return "\n".join(out)


def path_arrow(d, color="#1E293B", sw=1.8, marker="arr-dark", dash=None, start_marker=None):
    attrs = [
        f'd="{d}"',
        'fill="none"',
        f'stroke="{color}"',
        f'stroke-width="{sw}"',
        'stroke-linecap="round"',
        'stroke-linejoin="round"',
    ]
    if dash:
        attrs.append(f'stroke-dasharray="{dash}"')
    if start_marker:
        attrs.append(f'marker-start="url(#{start_marker})"')
    if marker:
        attrs.append(f'marker-end="url(#{marker})"')
    return f"<path {' '.join(attrs)}/>"


def pipe_reg_bar(x, y, w, h, top_tag, bot_tag):
    out = [
        rect(x, y, w, h, fill="url(#grad-storage)", stroke="#467A59", sw=1.3, rx=5, shadow=True),
        text(x + w / 2, y + 18, top_tag, size=9.0, weight="700", fill="#275338", mono=True),
        text(x + w / 2, y + 30, bot_tag, size=9.0, weight="700", fill="#275338", mono=True),
    ]
    by = y + h - 13
    pts = f"{x + 4},{by + 7} {x + w / 2},{by} {x + w - 4},{by + 7}"
    out.append(f'<polygon points="{pts}" fill="none" stroke="#467A59" stroke-width="1.1"/>')
    for ty in (290, 405, 515, 600):
        if y + 40 < ty < y + h - 22:
            out.append(
                f'<line x1="{x + 4}" y1="{ty}" x2="{x + w - 4}" y2="{ty}" '
                f'stroke="#84B596" stroke-width="1.1"/>'
            )
    return "\n".join(out)


def build():
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        """<defs>
  <linearGradient id="grad-compute" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#F2F8FF"/>
    <stop offset="100%" stop-color="#DCEBFA"/>
  </linearGradient>
  <linearGradient id="grad-storage" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#F2FAF0"/>
    <stop offset="100%" stop-color="#D6EDD0"/>
  </linearGradient>
  <linearGradient id="grad-control" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#FFF7F2"/>
    <stop offset="100%" stop-color="#FADEC9"/>
  </linearGradient>
  <linearGradient id="grad-io" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#F9F6FE"/>
    <stop offset="100%" stop-color="#E7DFF8"/>
  </linearGradient>
  <linearGradient id="grad-guard" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#FFFDF0"/>
    <stop offset="100%" stop-color="#FDE68A"/>
  </linearGradient>
  <marker id="arr-dark" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#1E293B"/>
  </marker>
  <marker id="arr-fwd" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.6" markerHeight="5.6" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#0E7490"/>
  </marker>
  <marker id="arr-ctrl" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#7C3AED"/>
  </marker>
  <marker id="arr-ctrl-rev" viewBox="0 0 10 10" refX="1.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
    <path d="M 9.5 1.6 L 1 5 L 9.5 8.4 z" fill="#7C3AED"/>
  </marker>
  <marker id="arr-obi" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.0" markerHeight="6.0" orient="auto">
    <path d="M 0.5 1.5 L 9 5 L 0.5 8.5 z" fill="#0F172A"/>
  </marker>
  <marker id="arr-guard" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#B45309"/>
  </marker>
</defs>""",
        rect(0, 0, W, H, fill="#FFFFFF", rx=0),
    ]

    # =========================================================================
    # 1. OUTER WRAPPER CONTAINER: MAGIA CV32E40PX Tile Wrapper
    # =========================================================================
    svg.append(rect(162, 16, 1126, 754, fill="#F8FAFC", stroke="#94A3B8", sw=1.5, rx=12))
    svg.append(text(182, 40, "MAGIA CV32E40PX Tile Wrapper", size=14.5, weight="700", fill="#0F172A", anchor="start"))
    svg.append(text(436, 40, "4-Stage In-Order RV32IMC Core + OBI Atomic In-Flight Guard", size=11.5, weight="500", fill="#475569", anchor="start"))

    svg.append(rect(174, 52, 1102, 708, fill="#FFFFFF", stroke="#CBD5E1", sw=1.0, rx=10, dash="6,4"))
    svg.append(text(1264, 40, "CV32E40PX Subsystem + Wrapper Logic", size=10.5, weight="600", fill="#64748B", anchor="end"))

    # =========================================================================
    # 2. TOP SHARED MANAGEMENT BAND (y=64..150): Sleep Unit, CSR File & XIF
    # =========================================================================
    # 2A: Sleep & Clock-Gating Unit (x=188..404)
    svg.append(rect(188, 64, 216, 86, fill="url(#grad-control)", stroke="#A85D34", sw=1.35, rx=7, shadow=True))
    svg.append(text(296, 86, "Sleep & Clock-Gating Unit", size=12, weight="700", fill="#5C2D12"))
    svg.append(text(296, 102, "Core Clock Gate & WFI / PULP Sleep", size=9.5, weight="500", fill="#7C4322"))
    svg.append(rect(202, 112, 188, 26, fill="#FFFFFF", stroke="#C67D53", sw=1.0, rx=4))
    svg.append(text(296, 129, "Monitors IF / Ctrl / LSU / APU Busy", size=9.5, weight="600", fill="#5C2D12"))

    svg.append(path_arrow("M 26 92 L 185 92", color="#7C3AED", sw=1.5, marker="arr-ctrl"))
    svg.append(text(92, 84, "Fetch Enable", size=10, weight="600", fill="#4C1D95"))
    svg.append(path_arrow("M 188 122 L 26 122", color="#7C3AED", sw=1.5, marker="arr-ctrl"))
    svg.append(text(92, 114, "Core Sleep", size=10, weight="600", fill="#4C1D95"))

    # 2B: Control & Status Registers (CSR File) (x=430..990)
    svg.append(rect(430, 64, 560, 86, fill="url(#grad-storage)", stroke="#467A59", sw=1.4, rx=7, shadow=True))
    svg.append(text(710, 85, "Control & Status Registers (CSR File)", size=12.5, weight="700", fill="#14532D"))
    svg.append(text(710, 100, "Machine/User Privilege State, Trap Vectors, Performance Counters & Debug Triggers", size=9.5, weight="500", fill="#166534"))

    svg.append(rect(444, 110, 168, 28, fill="#FFFFFF", stroke="#65A378", sw=1.0, rx=4))
    svg.append(text(528, 128, "MTVEC / MEPC / DEPC", size=9.5, weight="700", fill="#14532D", mono=True))

    svg.append(rect(626, 110, 170, 28, fill="#FFFFFF", stroke="#65A378", sw=1.0, rx=4))
    svg.append(text(711, 128, "MSTATUS / MIE / MIP / Cause", size=9.5, weight="700", fill="#14532D"))

    svg.append(rect(810, 110, 166, 28, fill="#FFFFFF", stroke="#65A378", sw=1.0, rx=4))
    svg.append(text(893, 128, "MHPM Counters & FP CSRs", size=9.5, weight="700", fill="#14532D"))

    # 2C: Optional CORE-V-XIF Extension Dispatcher / Interface (x=1014..1262)
    svg.append(rect(1014, 64, 248, 86, fill="url(#grad-io)", stroke="#65528F", sw=1.35, rx=7, dash="5,3"))
    svg.append(text(1138, 85, "CORE-V-XIF Extension I/F", size=12, weight="700", fill="#3B0764"))
    svg.append(text(1138, 101, "Compressed / Issue / Mem / Result", size=9.5, weight="500", fill="#581C87"))
    svg.append(rect(1028, 111, 220, 27, fill="#FFFFFF", stroke="#A78BFA", sw=1.0, rx=4, dash="3,2"))
    svg.append(text(1138, 128, "Optional (Tied-Off in MAGIA Wrap)", size=9.5, weight="600", fill="#6D28D9"))

    svg.append(path_arrow("M 1262 107 L 1314 107", color="#65528F", sw=1.4, marker="arr-ctrl", dash="4,3"))
    svg.append(rect(1318, 92, 116, 30, fill="#F5F3FF", stroke="#8B5CF6", sw=1.1, rx=5, dash="3,2"))
    svg.append(text(1376, 111, "XIF Tied-Off ('0)", size=9.5, weight="700", fill="#5B21B6", mono=True))

    # =========================================================================
    # 3. FOUR PIPELINE STAGE ZONES (y=194..672 — spacious 44px top corridor y=150..194!)
    # =========================================================================
    zones = [
        (188, 194, 222, 478, "#FEF9EC", "#E5D5B5", "IF STAGE", "Fetch, Align & RVC Expand"),
        (442, 194, 294, 478, "#F3F7FC", "#CBD5E1", "ID STAGE", "Decode, Control & 3R/2W RegFile"),
        (768, 194, 256, 478, "#F1F9F5", "#C2DFD0", "EX STAGE", "ALU, MAC, APU & LSU Issue"),
        (1056, 194, 206, 478, "#F7F5FC", "#D8D0EC", "WB & OBI GUARD", "LSU Align & Atomic Guard"),
    ]
    for zx, zy, zw, zh, zfill, zstroke, ztitle, zsub in zones:
        svg.append(rect(zx, zy, zw, zh, fill=zfill, stroke=zstroke, sw=1.15, rx=9))
        svg.append(text(zx + 14, zy + 21, ztitle, size=12.5, weight="700", fill="#0F172A", anchor="start"))
        svg.append(text(zx + 14, zy + 36, zsub, size=10, weight="500", fill="#475569", anchor="start"))
        svg.append(f'<line x1="{zx + 10}" y1="{zy + 45}" x2="{zx + zw - 10}" y2="{zy + 45}" stroke="{zstroke}" stroke-width="1"/>')

    # Three Inter-stage Pipeline Register Bars
    svg.append(pipe_reg_bar(416, 236, 20, 426, "IF", "ID"))
    svg.append(pipe_reg_bar(742, 236, 20, 426, "ID", "EX"))
    svg.append(pipe_reg_bar(1030, 236, 20, 426, "EX", "WB"))

    # =========================================================================
    # 4. IF STAGE BLOCKS (x=202..396)
    # =========================================================================
    # Block IF-1: Next-PC & Exception Vector MUX (y=248..340)
    svg.append(rect(202, 248, 194, 92, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(280, 269, "Next-PC & Trap MUX", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(280, 285, "Boot / Trap / MEPC / DEPC", size=9.5, weight="500", fill="#334155"))
    svg.append(text(280, 300, "Jump / Branch / HWLoop", size=9.5, weight="500", fill="#334155"))
    svg.append(mux_trap(342, 268, 42, 52, inset=9, fill="#FFFFFF", stroke="#3B6E9C", label="PC"))
    svg.append(text(270, 327, "32b Word-Aligned Target", size=9.0, weight="600", fill="#1D4ED8"))

    # External Static Boot / Trap / Hart Config inputs
    svg.append(path_arrow("M 26 282 L 199 282", color="#0E7490", sw=1.6, marker="arr-fwd"))
    svg.append(text(92, 271, "Boot / Halt / MTVEC", size=9.5, weight="600", fill="#0E7490"))
    svg.append(text(92, 297, "Hart ID (32b)", size=9.5, weight="500", fill="#334155"))

    # CSR Trap/EPC vectors -> IF Next-PC MUX via spacious y=172 top corridor!
    svg.append(path_arrow("M 488 150 L 488 172 L 299 172 L 299 245", color="#0E7490", sw=1.5, marker="arr-fwd"))
    svg.append(pill_label(394, 172, "EPC & Trap Base (32b)", w=132, h=15, bg="#ECFEFF", fg="#0E7490", size=9.2))

    # Block IF-2: Prefetch Buffer (y=362..478)
    svg.append(rect(202, 362, 194, 116, fill="url(#grad-storage)", stroke="#467A59", sw=1.4, rx=6, shadow=True))
    svg.append(text(299, 384, "Prefetch Buffer", size=12, weight="700", fill="#14532D"))
    svg.append(text(299, 399, "Prefetch FSM & Instr OBI Adapter", size=9.5, weight="500", fill="#166534"))
    svg.append(fifo_glyph(230, 411, w=58, h=17, slots=4, stroke="#467A59"))
    svg.append(text(337, 423, "4-Entry FIFO", size=10, weight="700", fill="#14532D"))
    svg.append(rect(214, 437, 170, 29, fill="#FFFFFF", stroke="#84B596", sw=1.0, rx=4))
    svg.append(text(299, 455, "Decoupled 32b Word Fetch", size=9.5, weight="600", fill="#1E293B"))

    svg.append(path_arrow("M 299 340 L 299 359", color="#1E293B", sw=1.8, marker="arr-dark"))

    # External Instruction OBI Bus (Left)
    svg.append(rect(14, 382, 134, 78, fill="#F1F5F9", stroke="#475569", sw=1.3, rx=7))
    svg.append(text(81, 404, "Instruction OBI", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(81, 420, "Req / Gnt / Addr (32b)", size=9.0, weight="500", fill="#334155"))
    svg.append(text(81, 434, "RValid / RData (32b)", size=9.0, weight="500", fill="#0E7490"))
    svg.append(text(81, 449, "External Memory Bus", size=8.8, weight="600", fill="#475569"))

    svg.append(path_arrow("M 202 406 L 151 406", color="#0F172A", sw=2.1, marker="arr-obi"))
    svg.append(path_arrow("M 148 436 L 199 436", color="#0E7490", sw=2.1, marker="arr-fwd"))

    # Block IF-3: Instruction Aligner (y=500..564)
    svg.append(rect(202, 500, 194, 64, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(299, 524, "Instruction Aligner", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(299, 541, "16b/32b Parcel Align & PC_IF", size=9.5, weight="500", fill="#334155"))
    svg.append(path_arrow("M 299 478 L 299 497", color="#1E293B", sw=1.9, marker="arr-dark"))

    # Block IF-4: Compressed Decoder (y=586..654)
    svg.append(rect(202, 586, 194, 68, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(299, 611, "Compressed Decoder", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(299, 628, "RVC 16b -> 32b Insn Expand", size=9.5, weight="600", fill="#1D4ED8", mono=True))
    svg.append(path_arrow("M 299 564 L 299 583", color="#1E293B", sw=1.9, marker="arr-dark"))

    # IF -> IF/ID Reg Bar (x=396 -> 413 = 17px!)
    svg.append(path_arrow("M 396 532 L 413 532", color="#0E7490", sw=1.6, marker="arr-fwd"))
    svg.append(path_arrow("M 396 620 L 413 620", color="#1E293B", sw=2.1, marker="arr-dark"))

    # =========================================================================
    # 5. ID STAGE BLOCKS (x=468..724)
    #    Top: Decoder & HWLoop | Middle: Int Ctrl & Main Ctrl | Bottom: RegFile & Op MUXes!
    #    (Putting RegFile & Op MUXes on the bottom row eliminates ALL module crossings!)
    # =========================================================================
    # Block ID-1 (Top, y=248..338): Instruction Decoder & Imm Gen + Optional HWLoop
    svg.append(rect(468, 248, 174, 90, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(555, 270, "Instruction Decoder", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(555, 286, "& Immediate Generator", size=10.5, weight="600", fill="#1E293B"))
    svg.append(text(555, 305, "RV32IMC + Opt. A / FPU / PULP", size=9.2, weight="500", fill="#334155"))
    svg.append(text(555, 321, "Extracts I/S/B/U/J Immediates", size=9.0, weight="500", fill="#475569"))

    svg.append(rect(652, 248, 72, 90, fill="#FFFBEB", stroke="#B45309", sw=1.2, rx=6, dash="4,3"))
    svg.append(text(688, 271, "HWLoop", size=10.5, weight="700", fill="#92400E"))
    svg.append(text(688, 286, "Regs (2x)", size=10, weight="600", fill="#92400E"))
    svg.append(text(688, 306, "Optional", size=9.0, weight="600", fill="#B45309"))
    svg.append(text(688, 320, "PULP ISA", size=9.0, weight="500", fill="#B45309"))

    # CSR <-> ID Stage vertical link (cleanly into Decoder / Ctrl at x=606)
    svg.append(path_arrow("M 606 153 L 606 245", color="#7C3AED", sw=1.4, marker="arr-ctrl", start_marker="arr-ctrl-rev", dash="4,3"))

    # Block ID-2 (Middle, y=356..466): Interrupt Controller & Main Pipeline Controller FSM
    svg.append(rect(468, 356, 108, 110, fill="url(#grad-control)", stroke="#A85D34", sw=1.35, rx=6, shadow=True))
    svg.append(text(522, 378, "Interrupt", size=11.5, weight="700", fill="#5C2D12"))
    svg.append(text(522, 394, "Controller", size=11.5, weight="700", fill="#5C2D12"))
    svg.append(text(522, 414, "32-ch IRQ Mask", size=9.3, weight="500", fill="#7C4322"))
    svg.append(text(522, 430, "& Priority Arb", size=9.3, weight="500", fill="#7C4322"))
    svg.append(text(522, 451, "IRQ Ack & ID[4:0]", size=8.8, weight="600", fill="#5C2D12", mono=True))

    svg.append(rect(592, 356, 132, 110, fill="url(#grad-control)", stroke="#A85D34", sw=1.35, rx=6, shadow=True))
    svg.append(text(658, 377, "Main Pipeline", size=11.5, weight="700", fill="#5C2D12"))
    svg.append(text(658, 393, "Controller FSM", size=11.5, weight="700", fill="#5C2D12"))
    svg.append(text(658, 412, "Stall / Flush / PC Set", size=9.3, weight="600", fill="#7C4322"))
    svg.append(text(658, 427, "Fwd Select & Hazard", size=9.3, weight="500", fill="#7C4322"))
    svg.append(text(658, 442, "Single-Step & Debug", size=9.3, weight="500", fill="#7C4322"))
    svg.append(text(658, 457, "Trap / Exception Ctrl", size=8.8, weight="600", fill="#5C2D12"))

    # Decoder -> Main Pipeline Controller (short 15px direct vertical arrow!)
    svg.append(path_arrow("M 616 338 L 616 353", color="#7C3AED", sw=1.45, marker="arr-ctrl"))
    # Int Ctrl -> Main Pipeline Controller
    svg.append(path_arrow("M 576 411 L 589 411", color="#7C3AED", sw=1.5, marker="arr-ctrl"))

    # Block ID-3 (Bottom, y=496..654): Multi-Port Register File (3R/2W) + Fwd & Op MUXes!
    svg.append(rect(468, 496, 138, 158, fill="url(#grad-storage)", stroke="#467A59", sw=1.4, rx=6, shadow=True))
    svg.append(text(537, 518, "Register File", size=12, weight="700", fill="#14532D"))
    svg.append(text(537, 534, "32 x 32b GPRs (+Opt FP)", size=9.3, weight="600", fill="#166534"))
    svg.append(regfile_banks_glyph(483, 545, w=108, rows=4, stroke="#467A59"))
    svg.append(rect(478, 594, 118, 48, fill="#FFFFFF", stroke="#84B596", sw=1.0, rx=4))
    svg.append(text(537, 612, "3 Read: RA, RB, RC", size=9.3, weight="700", fill="#14532D", mono=True))
    svg.append(text(537, 629, "2 Write: Port A & B", size=9.3, weight="700", fill="#0E7490", mono=True))

    svg.append(rect(624, 496, 100, 158, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(674, 516, "Fwd & Op", size=11, weight="700", fill="#0F172A"))
    svg.append(text(674, 530, "MUXes", size=11, weight="700", fill="#0F172A"))
    svg.append(mux_trap(638, 540, 34, 28, inset=5, fill="#FFFFFF", stroke="#3B6E9C", label="A", size=9.0))
    svg.append(mux_trap(638, 573, 34, 28, inset=5, fill="#FFFFFF", stroke="#3B6E9C", label="B", size=9.0))
    svg.append(mux_trap(638, 606, 34, 28, inset=5, fill="#FFFFFF", stroke="#3B6E9C", label="C", size=9.0))
    svg.append(op_circle(697, 564, "+", r=13, fill="#FFFFFF", stroke="#0E7490", size=11))
    svg.append(text(697, 590, "Jump", size=8.8, weight="600", fill="#0E7490"))
    svg.append(text(674, 646, "3x 32b Ops", size=9.0, weight="700", fill="#1D4ED8", mono=True))

    # Main Controller -> Fwd & Op MUXes (short 27px vertical control arrow!)
    svg.append(path_arrow("M 686 466 L 686 493", color="#7C3AED", sw=1.35, marker="arr-ctrl", dash="3,2"))
    # Decoder Immediates -> Fwd & Op MUXes (via clean gap x=584 between Int Ctrl 576 and Main Ctrl 592!)
    svg.append(path_arrow("M 584 338 L 584 476 L 650 476 L 650 493", color="#0E7490", sw=1.4, marker="arr-fwd"))

    # RegFile 3 Read Ports -> Fwd & Op MUXes (606 -> 621 = 15px clean arrows!)
    for ry in (554, 587, 620):
        svg.append(path_arrow(f"M 606 {ry} L 621 {ry}", color="#1E293B", sw=1.7, marker="arr-dark"))

    # Fwd & Op MUXes -> ID/EX Reg Bar (724 -> 739 = 15px clean arrows!)
    for ry in (554, 587, 620):
        svg.append(path_arrow(f"M 724 {ry} L 739 {ry}", color="#1E293B", sw=1.9, marker="arr-dark"))

    # IF/ID Bar (x=436) -> Decoder (y=293) & RegFile Read Addrs (y=560) — 29px clean horizontal legs!
    svg.append(path_arrow("M 436 293 L 465 293", color="#1E293B", sw=2.0, marker="arr-dark"))
    svg.append(path_arrow("M 436 560 L 465 560", color="#1E293B", sw=1.8, marker="arr-dark"))

    # External Interrupts & Debug Interface (Left-Bottom -> routed cleanly along dedicated slot x=448 & x=731, ZERO crossings!)
    svg.append(rect(14, 542, 134, 62, fill="#FEF1E8", stroke="#A85D34", sw=1.25, rx=7))
    svg.append(text(81, 563, "Interrupts (IRQ)", size=11, weight="700", fill="#5C2D12"))
    svg.append(text(81, 579, "IRQ[31:0] In", size=9.0, weight="500", fill="#7C4322", mono=True))
    svg.append(text(81, 593, "Ack & ID[4:0] Out", size=9.0, weight="500", fill="#7C4322", mono=True))

    svg.append(rect(14, 618, 134, 58, fill="#F5F3FF", stroke="#6D28D9", sw=1.25, rx=7))
    svg.append(text(81, 639, "Debug Interface", size=11, weight="700", fill="#4C1D95"))
    svg.append(text(81, 655, "Debug Req / Halted", size=9.0, weight="500", fill="#5B21B6"))
    svg.append(text(81, 667, "& Running Status", size=8.8, weight="500", fill="#5B21B6"))

    # IRQ route: Left (148, 573) -> down x=179 -> y=682 below IF -> up slot x=449 -> right (449->465 = 16px!) into Int Ctrl (y=411)
    svg.append(path_arrow("M 148 573 L 179 573 L 179 682 L 449 682 L 449 411 L 465 411", color="#B45309", sw=1.5, marker="arr-guard"))
    # Debug route: Left (148, 647) -> down x=171 -> y=694 below IF -> up slot x=457 -> right along y=486 gap -> up (486->469 = 17px!) into Main Ctrl!
    svg.append(path_arrow("M 148 647 L 171 647 L 171 694 L 457 694 L 457 486 L 622 486 L 622 469", color="#7C3AED", sw=1.4, marker="arr-ctrl", dash="4,3"))

    # =========================================================================
    # 6. EX STAGE BLOCKS (x=782..1012)
    # =========================================================================
    # Block EX-1: 32b Integer / Vector / BitManip ALU + Iterative Divider (x=782..938, y=248..354)
    svg.append(rect(782, 248, 156, 106, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(860, 269, "32b Integer & Vector ALU", size=11.0, weight="700", fill="#0F172A"))
    svg.append(text(860, 284, "Arith / Logic / BitManip / Cmp", size=8.9, weight="500", fill="#334155"))
    svg.append(op_circle(808, 317, "+/cmp", r=16, fill="#FFFFFF", stroke="#3B6E9C", size=8.5))
    svg.append(rect(831, 297, 98, 22, fill="#FFFFFF", stroke="#60A5FA", sw=1.0, rx=4))
    svg.append(text(880, 312, "PopCnt & Find-First-1", size=8.8, weight="600", fill="#1E3A8A"))
    svg.append(rect(831, 323, 98, 22, fill="#FFFFFF", stroke="#60A5FA", sw=1.0, rx=4))
    svg.append(text(880, 338, "Multi-Cycle Divider", size=8.8, weight="600", fill="#1E3A8A"))

    # Block EX-2: 32b Multiplier & Dot-Product MAC (x=782..938, y=368..446)
    svg.append(rect(782, 368, 156, 78, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(860, 389, "Multiplier / MAC Unit", size=11.2, weight="700", fill="#0F172A"))
    svg.append(text(860, 405, "32b Mul, Subword & Dot-Prod", size=9.0, weight="500", fill="#334155"))
    svg.append(op_circle(832, 426, "x", r=12, fill="#FFFFFF", stroke="#3B6E9C", size=10.5))
    svg.append(path_arrow("M 844 426 L 868 426", color="#3B6E9C", sw=1.3, marker="arr-dark"))
    svg.append(op_circle(883, 426, "+", r=12, fill="#FFFFFF", stroke="#3B6E9C", size=10.5))

    # Block EX-3: Optional APU Dispatcher & CVFPU (x=782..938, y=460..528)
    svg.append(rect(782, 460, 156, 68, fill="#FFFBEB", stroke="#B45309", sw=1.25, rx=6, dash="5,3"))
    svg.append(text(860, 482, "APU Disp & Optional CVFPU", size=10.6, weight="700", fill="#92400E"))
    svg.append(text(860, 498, "Clock-Gated FP Wrapper (FPU=1)", size=8.9, weight="500", fill="#B45309"))
    svg.append(text(860, 513, "1-Cycle / Multi-Cycle FP Lanes", size=8.8, weight="600", fill="#92400E"))

    # EX Result & Forwarding MUX (Write Port B) (x=964..1004, y=260..512)
    svg.append(mux_trap(964, 260, 40, 252, inset=34, fill="url(#grad-compute)", stroke="#0E7490", label="EX", size=10))
    svg.append(text(984, 402, "MUX", size=9.5, weight="700", fill="#0E7490"))

    # CSR Read Data (32b) -> EX MUX top input via spacious y=172 top corridor (x=948 has 10px clearance from ALU 938 and 16px horizontal leg to 964!)
    svg.append(path_arrow("M 893 150 L 893 172 L 948 172 L 948 276 L 961 276", color="#0E7490", sw=1.55, marker="arr-fwd"))
    svg.append(pill_label(920, 172, "CSR RData (32b)", w=104, h=15, bg="#ECFEFF", fg="#0E7490", size=9.2))

    # ALU, MAC, APU -> EX MUX (938 -> 961 = 23px clean direct horizontal arrows!)
    svg.append(path_arrow("M 938 318 L 961 318", color="#1E293B", sw=1.8, marker="arr-dark"))
    svg.append(path_arrow("M 938 407 L 961 407", color="#1E293B", sw=1.8, marker="arr-dark"))
    svg.append(path_arrow("M 938 486 L 961 486", color="#B45309", sw=1.5, marker="arr-guard", dash="4,3"))

    # ID/EX (x=762) -> ALU, MAC, APU, LSU-EX (762 -> 779 = 17px clean horizontal arrows!)
    svg.append(path_arrow("M 762 301 L 779 301", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 762 407 L 779 407", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 762 494 L 779 494", color="#B45309", sw=1.5, marker="arr-guard", dash="4,3"))
    svg.append(path_arrow("M 762 598 L 779 598", color="#1E293B", sw=2.0, marker="arr-dark"))

    # Block EX-4: Load-Store Unit — EX Issue Half (x=782..1004, y=544..654)
    svg.append(rect(782, 544, 222, 110, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.4, rx=6, shadow=True))
    svg.append(text(893, 566, "Load-Store Unit (EX Issue)", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(893, 582, "Addr Gen (OpA + OpB) & Misaligned Split", size=9.0, weight="500", fill="#334155"))
    svg.append(op_circle(810, 616, "+", r=15, fill="#FFFFFF", stroke="#3B6E9C", size=11))
    svg.append(rect(834, 596, 158, 44, fill="#FFFFFF", stroke="#60A5FA", sw=1.0, rx=4))
    svg.append(text(913, 614, "Byte-Enable [3:0] & WData Align", size=9.0, weight="600", fill="#1E293B"))
    svg.append(text(913, 630, "Data OBI Transaction Adapter", size=9.0, weight="600", fill="#0E7490"))

    # LSU-EX (1004) -> EX/WB Bar (1030): 23px clean arrow!
    svg.append(path_arrow("M 1004 598 L 1027 598", color="#1E293B", sw=2.1, marker="arr-dark"))

    # =========================================================================
    # 7. WB STAGE & MAGIA ATOMIC OBI GUARD (x=1070..1250, w=180 — generous padding!)
    # =========================================================================
    # Block WB-1: WB Result MUX (Write Port A) (y=252..366)
    svg.append(rect(1070, 252, 180, 114, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(1160, 274, "WB Result MUX", size=12, weight="700", fill="#0F172A"))
    svg.append(text(1160, 290, "RegFile Write Port A", size=10, weight="600", fill="#1D4ED8"))
    svg.append(mux_trap(1138, 300, 44, 52, inset=9, fill="#FFFFFF", stroke="#3B6E9C", label="WB"))

    # Block WB-2: Load-Store Unit — WB Completion Half (y=396..512)
    svg.append(rect(1070, 396, 180, 116, fill="url(#grad-storage)", stroke="#467A59", sw=1.35, rx=6, shadow=True))
    svg.append(text(1160, 419, "LSU (WB Align & Ext)", size=11.5, weight="700", fill="#14532D"))
    svg.append(text(1160, 436, "Byte / Half Sign & Zero Ext", size=9.5, weight="500", fill="#166534"))
    svg.append(text(1160, 452, "Misaligned Word Reassembly", size=9.5, weight="500", fill="#166534"))
    svg.append(rect(1084, 466, 152, 32, fill="#FFFFFF", stroke="#84B596", sw=1.0, rx=4))
    svg.append(text(1160, 486, "Max 2 In-Flight OBI Trans.", size=9.5, weight="700", fill="#14532D"))

    svg.append(path_arrow("M 1160 396 L 1160 369", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 1050 326 L 1067 326", color="#B45309", sw=1.5, marker="arr-guard", dash="4,3"))

    # Block WB-3: MAGIA Wrapper Highlight — OBI Atomic In-Flight Guard (y=538..654, w=180)
    svg.append(rect(1070, 538, 180, 116, fill="url(#grad-guard)", stroke="#B45309", sw=1.6, rx=7, shadow=True))
    svg.append(text(1160, 560, "MAGIA OBI Atomic Guard", size=11.5, weight="700", fill="#78350F"))
    svg.append(text(1160, 576, "Wrapper Serialization Logic", size=9.5, weight="600", fill="#92400E"))
    svg.append(rect(1082, 586, 156, 26, fill="#FFFFFF", stroke="#D97706", sw=1.0, rx=4))
    svg.append(text(1160, 603, "2-Deep In-Flight Count [1:0]", size=9.2, weight="700", fill="#78350F"))
    svg.append(rect(1082, 618, 156, 26, fill="#FFFFFF", stroke="#D97706", sw=1.0, rx=4))
    svg.append(text(1160, 635, "RV32A ATOP[5] Hold Gate", size=9.2, weight="700", fill="#B45309", mono=True))

    svg.append(path_arrow("M 1050 598 L 1067 598", color="#1E293B", sw=2.1, marker="arr-dark"))
    svg.append(path_arrow("M 1160 538 L 1160 515", color="#0E7490", sw=1.8, marker="arr-fwd"))

    # External Data OBI Bus (Right-Bottom, x=1304..1436)
    svg.append(rect(1304, 545, 132, 102, fill="#F1F5F9", stroke="#475569", sw=1.35, rx=7))
    svg.append(text(1370, 567, "Data OBI Bus", size=12, weight="700", fill="#0F172A"))
    svg.append(text(1370, 584, "Req / Gnt / WE / BE[3:0]", size=9.0, weight="500", fill="#334155"))
    svg.append(text(1370, 599, "Addr & WData (32b)", size=9.0, weight="500", fill="#334155"))
    svg.append(text(1370, 614, "RV32A ATOP[5:0]", size=9.0, weight="700", fill="#B45309", mono=True))
    svg.append(text(1370, 630, "RValid & RData (32b)", size=9.0, weight="600", fill="#0E7490"))

    svg.append(path_arrow("M 1250 580 L 1301 580", color="#0F172A", sw=2.3, marker="arr-obi"))
    svg.append(path_arrow("M 1304 618 L 1253 618", color="#0E7490", sw=2.1, marker="arr-fwd"))

    # =========================================================================
    # 8. DEDICATED BOTTOM FEEDBACK CORRIDOR (y=708..748): ZERO Module Crossings!
    # =========================================================================
    # Debug route (y=694 -> up slot x=458 -> y=485 gap -> up into Main Controller y=474!)
    # Wait: let's adjust Main Controller bottom to y=466 so 485 -> 469 is 16px!
    # We'll place Debug route cleanly along x=458 -> y=485 -> x=658 -> y=477 (into y=474). Let's make Middle row y=356..466!

    # Track 1 (y=710, Teal): EX Forwarding & Write Port B (from EX MUX x=1004, y=386 -> x=1016 -> y=710 -> left directly into RegFile bottom y=654 & OpMUX bottom y=654!)
    svg.append(path_arrow("M 1004 386 L 1016 386 L 1016 710 L 556 710 L 556 657", color="#0E7490", sw=1.8, marker="arr-fwd"))
    svg.append(dot(662, 710, "#0E7490"))
    svg.append(path_arrow("M 662 710 L 662 657", color="#0E7490", sw=1.6, marker="arr-fwd"))
    svg.append(pill_label(896, 710, "EX Forward & RegFile Write Port B (32b)", w=230, h=15, bg="#ECFEFF", fg="#0E7490", size=9.2))

    # Track 2 (y=729, Dark Slate): WB Writeback & Forward Port A (from WB MUX x=1250, y=309 -> x=1266 -> y=729 -> left directly into RegFile bottom y=654 & OpMUX bottom y=654!)
    svg.append(path_arrow("M 1250 309 L 1266 309 L 1266 729 L 518 729 L 518 657", color="#1E293B", sw=1.8, marker="arr-dark"))
    svg.append(dot(688, 729, "#1E293B"))
    svg.append(path_arrow("M 688 729 L 688 657", color="#1E293B", sw=1.6, marker="arr-dark"))
    svg.append(pill_label(1082, 729, "LSU / WB Writeback & Forward Port A (32b)", w=246, h=15, bg="#FFFFFF", fg="#1E293B", size=9.2))

    # Track 3 (y=747, Purple Dashed): Branch / Jump Redirect & Stall/Flush Control
    # Taps from EX ALU Branch Decision/Target (x=774) and ID Jump/Controller (x=712) -> left to IF Next-PC MUX (x=202, y=312)!
    svg.append(path_arrow("M 782 332 L 774 332 L 774 747 L 181 747 L 181 312 L 199 312", color="#7C3AED", sw=1.4, marker="arr-ctrl", dash="5,3"))
    svg.append(path_arrow("M 724 411 L 732 411 L 732 747", color="#7C3AED", sw=1.3, marker=None, dash="5,3"))
    svg.append(dot(732, 747, "#7C3AED"))
    svg.append(pill_label(362, 747, "Jump / Branch Redirect & Pipeline Stall / Flush", w=260, h=15, bg="#F5F3FF", fg="#6D28D9", size=9.2))

    # =========================================================================
    # 9. BOTTOM LEGEND & VERIFIED CONFIGURATION BAR (y=784..848)
    # =========================================================================
    svg.append(rect(16, 784, 830, 66, fill="#F8FAFC", stroke="#CBD5E1", sw=1.15, rx=8))
    svg.append(text(34, 804, "Visual Legend", size=11.5, weight="700", fill="#0F172A", anchor="start"))

    svg.append(rect(140, 793, 16, 13, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.1, rx=3))
    svg.append(text(162, 804, "Compute / Pipeline Logic", size=10, weight="500", fill="#1E293B", anchor="start"))

    svg.append(rect(318, 793, 16, 13, fill="url(#grad-storage)", stroke="#467A59", sw=1.1, rx=3))
    svg.append(text(340, 804, "RegFile / CSR / FIFO", size=10, weight="500", fill="#1E293B", anchor="start"))

    svg.append(rect(476, 793, 16, 13, fill="url(#grad-control)", stroke="#A85D34", sw=1.1, rx=3))
    svg.append(text(498, 804, "Controller / Sleep / IRQ", size=10, weight="500", fill="#1E293B", anchor="start"))

    svg.append(rect(650, 793, 16, 13, fill="url(#grad-guard)", stroke="#B45309", sw=1.2, rx=3))
    svg.append(text(672, 804, "MAGIA Wrapper Guard", size=10, weight="600", fill="#78350F", anchor="start"))

    svg.append(rect(34, 823, 18, 13, fill="#FFFBEB", stroke="#B45309", sw=1.1, rx=3, dash="3,2"))
    svg.append(text(58, 834, "Parameterized Optional Unit", size=10, weight="500", fill="#1E293B", anchor="start"))

    svg.append(path_arrow("M 232 830 L 266 830", color="#1E293B", sw=2.0, marker="arr-dark"))
    svg.append(text(274, 834, "Primary 32b Datapath / OBI Req", size=10, weight="500", fill="#1E293B", anchor="start"))

    svg.append(path_arrow("M 468 830 L 502 830", color="#0E7490", sw=1.8, marker="arr-fwd"))
    svg.append(text(510, 834, "Forwarding / OBI Read Return", size=10, weight="500", fill="#1E293B", anchor="start"))

    svg.append(path_arrow("M 692 830 L 726 830", color="#7C3AED", sw=1.4, marker="arr-ctrl", dash="4,3"))
    svg.append(text(734, 834, "Stall / Trap / Ctrl", size=10, weight="500", fill="#1E293B", anchor="start"))

    svg.append(rect(862, 784, 572, 66, fill="#F8FAFC", stroke="#CBD5E1", sw=1.15, rx=8))
    svg.append(text(880, 804, "Verified RTL Architecture & Wrapper Parameters", size=11.5, weight="700", fill="#0F172A", anchor="start"))
    svg.append(text(880, 822, "Base Core: 32b RV32IMC, 3R/2W RegFile, 4-Entry IF FIFO, 2-Deep OBI LSU (No I/D Cache, No PMP)", size=9.8, weight="500", fill="#334155", anchor="start"))
    svg.append(text(880, 838, "Configurable: RV32A Atomics (Serialized by OBI Guard), CVFPU / Zfinx, PULP HWLoop | XIF Tied-Off", size=9.8, weight="500", fill="#334155", anchor="start"))

    svg.append("</svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    out_path = Path(__file__).resolve().parent / "architecture.svg"
    out_path.write_text(build(), encoding="utf-8")
    print(f"Wrote {out_path}")
