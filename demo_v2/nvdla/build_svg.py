#!/usr/bin/env python3
"""Generate publication-grade SVG architecture diagram for NVDLA HLS_fp17_add."""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1380, 780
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


def text(x, y, lines, size=12, weight="600", fill="#0F172A", anchor="middle", line_gap=15, mono=False):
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
        rect(x - w / 2, y - h / 2, w, h, fill=bg, stroke=border, sw=0.9, rx=rx, opacity=0.94),
        text(x, y + size * 0.35, label, size=size, weight=weight, fill=fg, anchor="middle", mono=mono),
    ]
    return "\n".join(out)


def badge(cx, cy, num, fill="#1E293B", r=10):
    return "\n".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>',
        text(cx, cy + 3.8, str(num), size=11, weight="700", fill="#FFFFFF", anchor="middle"),
    ])


def dot(cx, cy, color="#1E293B", r=2.6):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>'


def op_circle(cx, cy, sym, r=13, fill="#FFFFFF", stroke="#2B5B84", sw=1.5, size=11.5):
    return "\n".join([
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>',
        text(cx, cy + size * 0.34, sym, size=size, weight="700", fill="#0F172A", anchor="middle", mono=True),
    ])


def fifo_glyph(x, y, w=44, h=15, slots=4, stroke="#65528F", fill="#FFFFFF"):
    out = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.1, rx=2)]
    step = w / slots
    for i in range(1, slots):
        lx = x + i * step
        out.append(
            f'<line x1="{lx:.1f}" y1="{y + 2}" x2="{lx:.1f}" y2="{y + h - 2}" '
            f'stroke="{stroke}" stroke-width="0.95"/>'
        )
    return "\n".join(out)


def mux_trap(x, y, w, h, inset=8, fill="#FFFFFF", stroke="#3B6E9C", label="MUX"):
    pts = f"{x},{y} {x + w},{y + inset} {x + w},{y + h - inset} {x},{y + h}"
    out = [
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.35" stroke-linejoin="round"/>'
    ]
    if label:
        out.append(text(x + w * 0.48, y + h / 2 + 3.5, label, size=9.5, weight="700", fill="#1E293B"))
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


def pipe_reg_bar(x, y, w, h, tag):
    out = [
        rect(x, y, w, h, fill="url(#grad-storage)", stroke="#467A59", sw=1.3, rx=5, shadow=True),
    ]
    by = y + h - 14
    pts = f"{x + 4},{by + 8} {x + w / 2},{by} {x + w - 4},{by + 8}"
    out.append(f'<polygon points="{pts}" fill="none" stroke="#467A59" stroke-width="1.1"/>')
    out.append(text(x + w / 2, y + 20, tag, size=9.5, weight="700", fill="#275338", mono=True))
    for ty in (176, 224, 326, 448, 548):
        if y + 36 < ty < y + h - 24:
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
  <linearGradient id="grad-compute-hi" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#E6F2FF"/>
    <stop offset="100%" stop-color="#C8E0FA"/>
  </linearGradient>
  <linearGradient id="grad-storage" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#F2FAF0"/>
    <stop offset="100%" stop-color="#D7EED0"/>
  </linearGradient>
  <linearGradient id="grad-control" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#FFF7F2"/>
    <stop offset="100%" stop-color="#FADEC9"/>
  </linearGradient>
  <linearGradient id="grad-io" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#F9F6FE"/>
    <stop offset="100%" stop-color="#E6DDF7"/>
  </linearGradient>
  <marker id="arr-dark" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.8" markerHeight="5.8" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#1E293B"/>
  </marker>
  <marker id="arr-exp" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.6" markerHeight="5.6" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#0E7490"/>
  </marker>
  <marker id="arr-exc" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#B45309"/>
  </marker>
  <marker id="arr-ctrl" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
    <path d="M 0.5 1.6 L 9 5 L 0.5 8.4 z" fill="#7C3AED"/>
  </marker>
</defs>""",
        rect(0, 0, W, H, fill="#FFFFFF", rx=0),
    ]

    # =========================================================================
    # 1. TOP CONTROL BAR: Pipeline FSM & Backpressure Stall Controller
    # =========================================================================
    svg.append(rect(194, 22, 1028, 56, fill="url(#grad-control)", stroke="#A85D34", sw=1.4, rx=8, shadow=True))
    svg.append(text(456, 46, "Pipeline FSM & Global Backpressure Stall Control", size=13.5, weight="700", fill="#5C2D12"))
    svg.append(text(456, 63, "Coordinates A/B/Result Valid-Ready handshakes and gates 4-stage pipeline enable", size=10.5, weight="500", fill="#7C4322"))

    svg.append(rect(744, 32, 148, 36, fill="#FFFFFF", stroke="#C67D53", sw=1.1, rx=5))
    svg.append(text(818, 48, "2-State Core FSM", size=11, weight="600", fill="#5C2D12"))
    svg.append(text(818, 61, "Idle / Stream Active", size=9.5, weight="500", fill="#7C4322"))

    svg.append(rect(910, 32, 198, 36, fill="#FFFFFF", stroke="#C67D53", sw=1.1, rx=5))
    svg.append(text(1009, 48, "Channel Stall Aggregator", size=11, weight="600", fill="#5C2D12"))
    svg.append(text(1009, 61, "Generates Stage Enable", size=9.5, weight="500", fill="#7C4322"))

    # =========================================================================
    # 2. FOUR PIPELINE STAGE ZONES (Soft Tinted Background Bands)
    # =========================================================================
    zones = [
        (194, 98, 240, 550, "#F3F7FC", "#CBD5E1", 1, "STAGE 1", "Unpack, Compare & Shift"),
        (468, 98, 250, 550, "#F2F9F6", "#C3DDD0", 2, "STAGE 2", "Align, Swap & 24b Add/Sub"),
        (752, 98, 258, 550, "#FEF9EF", "#E6D5B8", 4, "STAGE 3", "LZD, Normalize & RNE Eval"),
        (1044, 98, 178, 550, "#F7F5FC", "#D8D0EC", 5, "STAGE 4", "Round, Saturate & Pack"),
    ]
    for zx, zy, zw, zh, zfill, zstroke, bnum, ztitle, zsub in zones:
        svg.append(rect(zx, zy, zw, zh, fill=zfill, stroke=zstroke, sw=1.1, rx=10))
        svg.append(badge(zx + 22, zy + 22, bnum, fill="#1E293B", r=10))
        svg.append(text(zx + 39, zy + 20, ztitle, size=12.5, weight="700", fill="#0F172A", anchor="start"))
        svg.append(text(zx + 39, zy + 35, zsub, size=10.5, weight="500", fill="#475569", anchor="start"))
        svg.append(f'<line x1="{zx + 12}" y1="{zy + 45}" x2="{zx + zw - 12}" y2="{zy + 45}" stroke="{zstroke}" stroke-width="1"/>')

    # Inter-stage Pipeline Register Bars (R1: x=441..461, R2: x=725..745, R3: x=1017..1037)
    svg.append(pipe_reg_bar(441, 134, 20, 504, "R1"))
    svg.append(pipe_reg_bar(725, 134, 20, 504, "R2"))
    svg.append(pipe_reg_bar(1017, 134, 20, 504, "R3"))

    # Dashed control lines from Top Stall Control to Register Bars
    for rx_mid in (451, 735, 1027):
        svg.append(path_arrow(f"M {rx_mid} 78 L {rx_mid} 131", color="#7C3AED", sw=1.35, marker="arr-ctrl", dash="4,3"))
    svg.append(pill_label(735, 89, "Stage En", w=58, h=15, bg="#FFFFFF", fg="#6D28D9", size=9.5))

    # =========================================================================
    # 3. INPUT STREAMING CHANNELS (Left) + Clean Unified Handshake Control Trunk
    # =========================================================================
    # Operand A Input Adapter (x=62..158)
    svg.append(rect(62, 216, 96, 104, fill="url(#grad-io)", stroke="#65528F", sw=1.4, rx=7, shadow=True))
    svg.append(text(110, 238, "Operand A", size=12, weight="700", fill="#2E1065"))
    svg.append(text(110, 253, "Stream Buffer", size=10, weight="500", fill="#5B21B6"))
    svg.append(fifo_glyph(88, 263, w=44, h=15, slots=4, stroke="#65528F"))
    svg.append(text(110, 294, "Valid / Ready", size=9.5, weight="500", fill="#4C1D95"))
    svg.append(text(110, 309, "FP17 [1|6|10]", size=9.0, weight="700", fill="#4C1D95", mono=True))

    svg.append(path_arrow("M 16 268 L 59 268", color="#1E293B", sw=2.4, marker="arr-dark"))
    svg.append(text(37, 253, "In A", size=11, weight="700", fill="#0F172A"))
    svg.append(text(37, 286, "17b", size=10, weight="600", fill="#334155", mono=True))

    # Operand B Input Adapter (x=62..158)
    svg.append(rect(62, 448, 96, 104, fill="url(#grad-io)", stroke="#65528F", sw=1.4, rx=7, shadow=True))
    svg.append(text(110, 470, "Operand B", size=12, weight="700", fill="#2E1065"))
    svg.append(text(110, 485, "Stream Buffer", size=10, weight="500", fill="#5B21B6"))
    svg.append(fifo_glyph(88, 495, w=44, h=15, slots=4, stroke="#65528F"))
    svg.append(text(110, 526, "Valid / Ready", size=9.5, weight="500", fill="#4C1D95"))
    svg.append(text(110, 541, "FP17 [1|6|10]", size=9.0, weight="700", fill="#4C1D95", mono=True))

    svg.append(path_arrow("M 16 500 L 59 500", color="#1E293B", sw=2.4, marker="arr-dark"))
    svg.append(text(37, 485, "In B", size=11, weight="700", fill="#0F172A"))
    svg.append(text(37, 518, "17b", size=10, weight="600", fill="#334155", mono=True))

    # Unified Input Handshake status trunk (vertical axis x=110 connects Operand B -> Operand A -> Top Control cleanly!)
    svg.append(path_arrow("M 110 216 L 110 50 Q 110 42 118 42 L 191 42", color="#7C3AED", sw=1.35, marker="arr-ctrl", dash="5,3"))
    svg.append(path_arrow("M 110 448 L 110 320", color="#7C3AED", sw=1.3, marker=None, dash="5,3"))
    svg.append(pill_label(110, 128, "A/B Valid & Ready", w=104, h=16, bg="#FFFFFF", fg="#6D28D9", size=9.5))

    # Output Handshake control line
    svg.append(path_arrow("M 1222 50 L 1284 50 Q 1292 50 1292 58 L 1292 307", color="#7C3AED", sw=1.35, marker="arr-ctrl", dash="5,3"))
    svg.append(pill_label(1292, 150, "Out Ready/En", w=84, h=16, bg="#FFFFFF", fg="#6D28D9", size=9.5))

    # =========================================================================
    # 4. STAGE 1 BLOCKS (x=210..420): Unpack, Special-Case, Compare & Shift Calc
    # =========================================================================
    # Block 1A (Top): Sign & Special-Case Detect
    svg.append(rect(210, 152, 210, 94, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(298, 173, "Sign & Special-Case Detect", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(298, 190, "NaN (Exp=0x3F, M!=0) & Non-Zero", size=9.5, weight="500", fill="#334155"))
    svg.append(text(298, 205, "Effective Op: ~(SignA ^ SignB)", size=9.5, weight="500", fill="#334155"))
    svg.append(op_circle(394, 214, "XNOR", r=16, fill="#FFFFFF", stroke="#3B6E9C", size=9.0))
    svg.append(rect(220, 216, 134, 20, fill="#FFFBEB", stroke="#D97706", sw=1.0, rx=4))
    svg.append(text(287, 230, "NaN Payload Bypass", size=9.5, weight="600", fill="#92400E"))

    # Block 1B (Middle): Magnitude Compare & Max Exponent Select
    svg.append(rect(210, 270, 210, 126, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(315, 291, "Magnitude Compare & Exp Diff", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(315, 307, "Compares Exp (6b) & Mant (10b)", size=9.5, weight="500", fill="#334155"))
    svg.append(op_circle(246, 344, ">= ?", r=16, fill="#FFFFFF", stroke="#3B6E9C", size=10.0))
    svg.append(text(246, 376, "|A| >= |B|", size=9.5, weight="600", fill="#1E293B", mono=True))
    svg.append(op_circle(312, 344, "|Ea-Eb|", r=18, fill="#FFFFFF", stroke="#0E7490", size=8.8))
    svg.append(text(312, 376, "Exp Diff 6b", size=9.5, weight="600", fill="#0E7490"))
    svg.append(mux_trap(360, 320, 44, 52, inset=9, fill="#FFFFFF", stroke="#0E7490", label="MUX"))
    svg.append(text(382, 386, "Max Exp", size=9.5, weight="600", fill="#0E7490"))

    # Block 1C (Bottom): Unpack Mantissa & Dual Shift-Amount Pre-Calc
    svg.append(rect(210, 422, 210, 176, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(315, 444, "Unpack & Alignment Shift Calc", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(315, 460, "Prepends Implicit Bit -> 11b Mantissa", size=9.5, weight="500", fill="#334155"))
    svg.append(rect(220, 474, 190, 48, fill="#FFFFFF", stroke="#93C5FD", sw=1.1, rx=5))
    svg.append(text(315, 493, "Operand A Mantissa {1b, 10b}", size=10, weight="600", fill="#1E293B"))
    svg.append(text(315, 509, "+ Shift Count A (7b: 12 or 12-dE)", size=9.5, weight="500", fill="#475569"))

    svg.append(rect(220, 534, 190, 48, fill="#FFFFFF", stroke="#93C5FD", sw=1.1, rx=5))
    svg.append(text(315, 553, "Operand B Mantissa {1b, 10b}", size=10, weight="600", fill="#1E293B"))
    svg.append(text(315, 569, "+ Shift Count B (7b: 12 or 12-dE)", size=9.5, weight="500", fill="#475569"))

    # Input Buffers -> Stage 1 routing (Generous 22px+ horizontal entry legs!)
    # Trunk A at x=172 (outside Stage 1 zone x=194), entry legs 172 -> 207 (35px!)
    svg.append(path_arrow("M 158 268 L 172 268 L 172 192 L 207 192", color="#1E293B", sw=1.7, marker="arr-dark"))
    svg.append(path_arrow("M 172 268 L 172 324 L 207 324", color="#0E7490", sw=1.7, marker="arr-exp"))
    svg.append(path_arrow("M 172 324 L 172 498 L 217 498", color="#1E293B", sw=1.8, marker="arr-dark"))
    svg.append(dot(172, 268, "#1E293B"))
    svg.append(dot(172, 324, "#0E7490"))

    # Trunk B at x=184, entry legs 184 -> 207 (23px!) and 184 -> 217 (33px!)
    svg.append(path_arrow("M 158 500 L 184 500 L 184 558 L 217 558", color="#1E293B", sw=1.8, marker="arr-dark"))
    svg.append(path_arrow("M 184 500 L 184 356 L 207 356", color="#0E7490", sw=1.6, marker="arr-exp"))
    svg.append(path_arrow("M 184 356 L 184 222 L 207 222", color="#B45309", sw=1.45, marker="arr-exc"))
    svg.append(dot(184, 500, "#1E293B"))
    svg.append(dot(184, 356, "#0E7490"))

    # Internal vertical link: Exp Diff & |A|>=|B| down to Shift Calc
    svg.append(path_arrow("M 312 396 L 312 419", color="#0E7490", sw=1.5, marker="arr-exp"))

    # Stage 1 -> R1 connections (420 -> 438 = 18px clean arrows!)
    svg.append(path_arrow("M 420 176 L 438 176", color="#B45309", sw=1.6, marker="arr-exc"))
    svg.append(path_arrow("M 420 214 L 438 214", color="#0E7490", sw=1.6, marker="arr-exp"))
    svg.append(path_arrow("M 420 346 L 438 346", color="#0E7490", sw=1.8, marker="arr-exp"))
    svg.append(path_arrow("M 410 498 L 438 498", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 410 558 L 438 558", color="#1E293B", sw=1.9, marker="arr-dark"))

    # =========================================================================
    # 5. STAGE 2 BLOCKS (x=486..706): Alignment Shifters, Swap MUX & 24b Add/Sub
    # =========================================================================
    svg.append(rect(486, 154, 220, 86, fill="#FFFFFF", stroke="#94A3B8", sw=1.2, rx=6, dash="4,3"))
    svg.append(text(596, 173, "Exponent, Sign & NaN Pipeline", size=11, weight="700", fill="#334155"))
    svg.append(path_arrow("M 461 188 L 722 188", color="#B45309", sw=1.5, marker="arr-exc"))
    svg.append(pill_label(596, 188, "NaN Flags & 16b Payload", w=142, h=15, bg="#FFFBEB", fg="#92400E", size=9.5))
    svg.append(path_arrow("M 461 220 L 722 220", color="#0E7490", sw=1.7, marker="arr-exp"))
    svg.append(pill_label(596, 220, "Max Exp (6b) & Res Sign (1b)", w=162, h=15, bg="#ECFEFF", fg="#0E7490", size=9.5))

    # Dual Bidirectional Alignment Barrel Shifters (x=488..596, w=108)
    svg.append(rect(488, 270, 108, 100, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(542, 291, "Align Shifter A", size=11, weight="700", fill="#0F172A"))
    svg.append(text(542, 306, "11b -> 23b", size=10, weight="600", fill="#1D4ED8", mono=True))
    svg.append(op_circle(542, 338, "<< / >>", r=18, fill="#FFFFFF", stroke="#3B6E9C", size=9.5))

    svg.append(rect(488, 496, 108, 100, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(542, 517, "Align Shifter B", size=11, weight="700", fill="#0F172A"))
    svg.append(text(542, 532, "11b -> 23b", size=10, weight="600", fill="#1D4ED8", mono=True))
    svg.append(op_circle(542, 564, "<< / >>", r=18, fill="#FFFFFF", stroke="#3B6E9C", size=9.5))

    # R1 (x=461) -> Dual Shifters (x=488): vertical turn at x=471, horizontal leg 471 -> 485 (14px clean arrow!)
    svg.append(path_arrow("M 461 498 L 471 498 L 471 320 L 485 320", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 461 558 L 485 558", color="#1E293B", sw=1.9, marker="arr-dark"))

    # Magnitude Swap MUXes (x=488..596)
    svg.append(rect(488, 392, 108, 82, fill="#FFFFFF", stroke="#3B6E9C", sw=1.25, rx=6, shadow=True))
    svg.append(text(542, 412, "Operand Swap", size=11, weight="700", fill="#0F172A"))
    svg.append(text(542, 427, "2x2 MUX (23b)", size=9.5, weight="600", fill="#334155", mono=True))
    svg.append('<line x1="508" y1="440" x2="576" y2="462" stroke="#3B6E9C" stroke-width="1.4"/>')
    svg.append('<line x1="508" y1="462" x2="576" y2="440" stroke="#3B6E9C" stroke-width="1.4"/>')
    svg.append('<line x1="508" y1="440" x2="576" y2="440" stroke="#93C5FD" stroke-width="1.1" stroke-dasharray="3,2"/>')
    svg.append('<line x1="508" y1="462" x2="576" y2="462" stroke="#93C5FD" stroke-width="1.1" stroke-dasharray="3,2"/>')

    svg.append(path_arrow("M 542 370 L 542 389", color="#1E293B", sw=1.7, marker="arr-dark"))
    svg.append(path_arrow("M 542 496 L 542 477", color="#1E293B", sw=1.7, marker="arr-dark"))

    # Badge (3) + Signed 24b Mantissa Adder / Subtractor (x=614..708, w=94)
    svg.append(rect(614, 294, 94, 278, fill="url(#grad-compute-hi)", stroke="#2563EB", sw=1.55, rx=8, shadow=True))
    svg.append(badge(661, 320, 3, fill="#1D4ED8", r=10))
    svg.append(text(661, 348, ["Signed", "Mantissa", "Add / Sub"], size=11.5, weight="700", fill="#0F172A", line_gap=14))
    svg.append(op_circle(661, 424, "+ / -", r=23, fill="#FFFFFF", stroke="#1D4ED8", sw=1.8, size=13.5))
    svg.append(text(661, 472, ["2's Comp", "23b + 23b"], size=9.5, weight="600", fill="#1E3A8A", line_gap=13, mono=True))
    svg.append(rect(622, 504, 78, 52, fill="#FFFFFF", stroke="#60A5FA", sw=1.1, rx=5))
    svg.append(text(661, 523, "24b Output", size=10, weight="700", fill="#0F172A", mono=True))
    svg.append(text(661, 538, "[23] Carry", size=9.5, weight="500", fill="#334155", mono=True))
    svg.append(text(661, 551, "[22:0] Mag", size=9.5, weight="500", fill="#334155", mono=True))

    # Swap (596) -> Adder (614): 15px clean arrows!
    svg.append(path_arrow("M 596 416 L 611 416", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 596 450 L 611 450", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 461 254 L 661 254 L 661 291", color="#0E7490", sw=1.45, marker="arr-exp"))
    svg.append(pill_label(572, 254, "Eff. Add/Sub (1b)", w=104, h=15, bg="#FFFFFF", fg="#0E7490", size=9.5))

    # Adder 24b output (708) -> R2 (725): 14px clean arrow!
    svg.append(path_arrow("M 708 424 L 722 424", color="#1E293B", sw=2.4, marker="arr-dark"))

    # =========================================================================
    # 6. STAGE 3 BLOCKS (x=770..998): LZD, Left Normalize, Exp Adjust & RNE Eval
    # =========================================================================
    svg.append(path_arrow("M 745 162 L 1014 162", color="#B45309", sw=1.5, marker="arr-exc"))
    svg.append(pill_label(882, 162, "NaN Flags, Payload & Sign", w=154, h=15, bg="#FFFBEB", fg="#92400E", size=9.5))

    # Block 3A (Upper): Exponent Adjust & Underflow/Overflow Check (y=180..274)
    svg.append(rect(770, 180, 228, 94, fill="url(#grad-compute)", stroke="#0E7490", sw=1.35, rx=6, shadow=True))
    svg.append(text(884, 199, "Exponent Adjust & Range Check", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(884, 214, "Carry[23]: Exp + 1  |  Norm: Exp - LZC", size=9.5, weight="500", fill="#334155"))
    svg.append(op_circle(802, 246, "+1/-", r=16, fill="#FFFFFF", stroke="#0E7490", size=9.5))
    svg.append(path_arrow("M 818 246 L 838 246", color="#0E7490", sw=1.4, marker="arr-exp"))
    svg.append(mux_trap(841, 226, 44, 40, inset=7, fill="#FFFFFF", stroke="#0E7490", label="MUX"))
    svg.append(path_arrow("M 885 246 L 903 246", color="#0E7490", sw=1.4, marker="arr-exp"))
    svg.append(rect(906, 230, 82, 32, fill="#FFFFFF", stroke="#0E7490", sw=1.0, rx=4))
    svg.append(text(947, 244, "Norm Exp 6b", size=9.5, weight="700", fill="#0E7490"))
    svg.append(text(947, 256, "& Ovfl/Zero", size=9.0, weight="500", fill="#334155"))

    # Max Exp from R2 (745) into Block 3A (770): 22px clean arrow!
    svg.append(path_arrow("M 745 220 L 767 220", color="#0E7490", sw=1.7, marker="arr-exp"))
    # Block 3A (998) -> R3 (1017): 16px clean arrow!
    svg.append(path_arrow("M 998 228 L 1014 228", color="#0E7490", sw=1.8, marker="arr-exp"))

    # Block 3B (Middle-Left): Leading-Zero Detector (x=770..894, y=314..390)
    svg.append(rect(770, 314, 124, 76, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(832, 336, "Leading-Zero", size=11, weight="700", fill="#0F172A"))
    svg.append(text(832, 351, "Detector (LZD)", size=11, weight="700", fill="#0F172A"))
    svg.append(text(832, 371, "23b -> 5b LZC", size=9.5, weight="600", fill="#1D4ED8", mono=True))

    # Block 3C (Lower-Left): Normalization Left Shifter (x=770..894, y=416..500)
    svg.append(rect(770, 416, 124, 84, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(832, 436, "Norm Shifter", size=11, weight="700", fill="#0F172A"))
    svg.append(text(832, 451, "23b << LZC", size=9.5, weight="600", fill="#1D4ED8", mono=True))
    svg.append(op_circle(832, 476, "<<", r=15, fill="#FFFFFF", stroke="#3B6E9C", size=10.5))

    # LZC (5b) dual fan-out: up at x=802 directly into (+1/-) bottom (unobstructed!), down at x=832 into Norm Shifter
    svg.append(path_arrow("M 802 314 L 802 277", color="#0E7490", sw=1.5, marker="arr-exp"))
    svg.append(path_arrow("M 832 390 L 832 413", color="#0E7490", sw=1.5, marker="arr-exp"))
    svg.append(pill_label(864, 402, "LZC 5b", w=48, h=14, bg="#ECFEFF", fg="#0E7490", size=9.0, mono=True))

    # R2 (x=745) -> Stage 3 trunk at x=755, entry legs 755 -> 767 (12px+ clean arrows!)
    svg.append(path_arrow("M 745 424 L 755 424 L 755 352 L 767 352", color="#1E293B", sw=1.8, marker="arr-dark"))
    svg.append(path_arrow("M 755 424 L 755 458 L 767 458", color="#1E293B", sw=1.8, marker="arr-dark"))
    svg.append(dot(755, 424, "#1E293B"))
    svg.append(dot(755, 352, "#1E293B"))

    # Carry[23] bypass to Carry/Norm MUX (routed cleanly at y=294; pill placed at x=892, clear of x=802 LZC arrow!)
    svg.append(path_arrow("M 755 352 L 755 294 L 912 294 L 912 378 L 927 378", color="#1E293B", sw=1.5, marker="arr-dark"))
    svg.append(pill_label(892, 294, "Carry[23] & Sum>>1", w=122, h=15, bg="#FFFFFF", fg="#1E293B", size=9.0))

    # Carry / Norm Select MUX (x=930..984)
    svg.append(mux_trap(930, 360, 54, 108, inset=18, fill="url(#grad-compute)", stroke="#2563EB", label="MUX"))
    svg.append(text(957, 429, "22b", size=9.5, weight="700", fill="#1D4ED8", mono=True))
    svg.append(path_arrow("M 894 456 L 912 456 L 912 444 L 927 444", color="#1E293B", sw=1.8, marker="arr-dark"))

    # Block 3D (Bottom): RNE Rounding Evaluator (x=770..998, y=522..626)
    svg.append(rect(770, 522, 228, 104, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(884, 544, "Round-to-Nearest-Even (RNE)", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(884, 561, "Checks LSB [12], Guard [11] & Sticky [10:0]", size=9.5, weight="500", fill="#334155"))
    svg.append(rect(784, 574, 200, 40, fill="#FFFFFF", stroke="#93C5FD", sw=1.0, rx=4))
    svg.append(text(884, 591, "Outputs: Round Carry (1b)", size=9.5, weight="600", fill="#1E293B"))
    svg.append(text(884, 605, "& Mantissa All-1s Rollover Flag", size=9.5, weight="500", fill="#475569"))

    # Norm MUX (984) -> R3 (1017) & down to RNE Evaluator
    svg.append(path_arrow("M 984 414 L 1014 414", color="#1E293B", sw=2.1, marker="arr-dark"))
    svg.append(dot(998, 414, "#1E293B"))
    svg.append(path_arrow("M 998 414 L 998 504 L 884 504 L 884 519", color="#1E293B", sw=1.5, marker="arr-dark"))
    svg.append(pill_label(942, 504, "GRS [12:0]", w=68, h=14, bg="#FFFFFF", fg="#334155", size=9.0, mono=True))

    # RNE Evaluator (998) -> R3 (1017): 16px clean arrow!
    svg.append(path_arrow("M 998 574 L 1014 574", color="#0E7490", sw=1.6, marker="arr-exp"))

    # =========================================================================
    # 7. STAGE 4 BLOCKS (x=1060..1206, w=146): Round, Saturate & Pack
    # =========================================================================
    # Block 4A (Upper): Final Exponent & Overflow Saturation MUX
    svg.append(rect(1060, 182, 146, 110, fill="url(#grad-compute)", stroke="#0E7490", sw=1.35, rx=6, shadow=True))
    svg.append(text(1133, 203, "Final Exponent", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(1133, 218, "& Saturation MUX", size=11, weight="700", fill="#0F172A"))
    svg.append(text(1133, 236, "Rollover: Exp + 1", size=9.5, weight="500", fill="#334155"))
    svg.append(text(1133, 251, "Ovfl Sat -> 0x3E", size=9.5, weight="600", fill="#0E7490", mono=True))
    svg.append(text(1133, 266, "NaN -> In Exp (0x3F)", size=9.5, weight="600", fill="#92400E", mono=True))

    # R3 (1037) -> Block 4A (1060): 20px clean horizontal arrow!
    svg.append(path_arrow("M 1037 162 L 1133 162 L 1133 179", color="#B45309", sw=1.5, marker="arr-exc"))
    svg.append(path_arrow("M 1037 228 L 1057 228", color="#0E7490", sw=1.8, marker="arr-exp"))

    # Block 4B (Middle): Mantissa Rounding (+1) & Exception MUX
    svg.append(rect(1060, 326, 146, 148, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.35, rx=6, shadow=True))
    svg.append(text(1133, 347, "Mantissa Round", size=11.5, weight="700", fill="#0F172A"))
    svg.append(text(1133, 362, "& Exception MUX", size=11, weight="700", fill="#0F172A"))
    svg.append(op_circle(1092, 404, "+1", r=17, fill="#FFFFFF", stroke="#3B6E9C", size=10.5))
    svg.append(path_arrow("M 1109 404 L 1135 404", color="#3B6E9C", sw=1.4, marker="arr-dark"))
    svg.append(mux_trap(1138, 380, 44, 54, inset=9, fill="#FFFFFF", stroke="#3B6E9C", label="MUX"))
    svg.append(text(1133, 450, "Ovfl -> 0x3FF (Max)", size=9.5, weight="600", fill="#1D4ED8", mono=True))
    svg.append(text(1133, 464, "NaN -> Payload 10b", size=9.5, weight="600", fill="#92400E", mono=True))

    # R3 (1037) -> Block 4B (1060): trunk at x=1046, horizontal legs 1046 -> 1057 (11px+ clean!)
    svg.append(path_arrow("M 1037 404 L 1057 404", color="#1E293B", sw=2.0, marker="arr-dark"))
    svg.append(path_arrow("M 1037 574 L 1046 574 L 1046 442 L 1057 442", color="#0E7490", sw=1.5, marker="arr-exp"))
    svg.append(dot(1046, 442, "#0E7490"))
    svg.append(path_arrow("M 1046 442 L 1046 272 L 1057 272", color="#0E7490", sw=1.35, marker="arr-exp"))

    # Block 4C (Lower): FP17 Bit-Field Packer [1s | 6e | 10m]
    svg.append(rect(1060, 508, 146, 114, fill="url(#grad-compute-hi)", stroke="#2563EB", sw=1.45, rx=7, shadow=True))
    svg.append(text(1133, 531, "FP17 Bit Packer", size=12, weight="700", fill="#0F172A"))
    svg.append(text(1133, 547, "Concatenates 17b Word", size=9.5, weight="500", fill="#334155"))
    svg.append(rect(1071, 562, 22, 24, fill="#FCE7F3", stroke="#BE185D", sw=1.0, rx=2))
    svg.append(text(1082, 578, "S", size=9.5, weight="700", fill="#9D174D", mono=True))
    svg.append(rect(1093, 562, 42, 24, fill="#E0F2FE", stroke="#0369A1", sw=1.0, rx=2))
    svg.append(text(1114, 578, "E:6b", size=9.5, weight="700", fill="#075985", mono=True))
    svg.append(rect(1135, 562, 60, 24, fill="#DCFCE7", stroke="#15803D", sw=1.0, rx=2))
    svg.append(text(1165, 578, "M:10b", size=9.5, weight="700", fill="#166534", mono=True))
    svg.append(text(1133, 606, "17-bit Result Word", size=9.5, weight="600", fill="#1E3A8A"))

    # Block 4B & 4A -> Packer (Clean vertical into top of Packer, no tight U-turn!)
    svg.append(path_arrow("M 1118 474 L 1118 505", color="#1E293B", sw=1.9, marker="arr-dark"))
    svg.append(path_arrow("M 1206 236 L 1216 236 L 1216 492 L 1168 492 L 1168 505", color="#0E7490", sw=1.6, marker="arr-exp"))

    # =========================================================================
    # 8. OUTPUT STREAMING CHANNEL (Right: x=1248..1336)
    # =========================================================================
    svg.append(rect(1248, 310, 88, 126, fill="url(#grad-io)", stroke="#65528F", sw=1.45, rx=7, shadow=True))
    svg.append(badge(1292, 330, 6, fill="#4C1D95", r=10))
    svg.append(text(1292, 355, "Result Reg", size=11.5, weight="700", fill="#2E1065"))
    svg.append(text(1292, 370, "& Handshake", size=10, weight="500", fill="#5B21B6"))
    svg.append(fifo_glyph(1270, 381, w=44, h=15, slots=3, stroke="#65528F"))
    svg.append(text(1292, 411, "Valid / Ready", size=9.5, weight="500", fill="#4C1D95"))
    svg.append(text(1292, 425, "FP17 [1|6|10]", size=9.0, weight="700", fill="#4C1D95", mono=True))

    # Packer (1206) -> Output Result Reg (1248): vertical at x=1230, horizontal 1230 -> 1245 (15px clean arrow!)
    svg.append(path_arrow("M 1206 566 L 1230 566 L 1230 373 L 1245 373", color="#1E293B", sw=2.3, marker="arr-dark"))

    # Final External Output Arrow
    svg.append(path_arrow("M 1336 373 L 1368 373", color="#1E293B", sw=2.4, marker="arr-dark"))
    svg.append(text(1352, 358, "Out", size=11, weight="700", fill="#0F172A"))
    svg.append(text(1352, 391, "17b", size=10, weight="600", fill="#334155", mono=True))

    # =========================================================================
    # 9. BOTTOM COMPANION BAR: Verified FP17 Bit-Field Format & Compact Legend
    # =========================================================================
    svg.append(rect(24, 666, 616, 94, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8))
    svg.append(text(40, 688, "Verified NVDLA FP17 Format (17-bit Custom Floating-Point: 1s + 6e + 10m)", size=12, weight="700", fill="#0F172A", anchor="start"))

    svg.append(text(46, 706, "16", size=9.5, weight="700", fill="#475569", mono=True, anchor="start"))
    svg.append(text(124, 706, "15", size=9.5, weight="700", fill="#475569", mono=True, anchor="start"))
    svg.append(text(308, 706, "10", size=9.5, weight="700", fill="#475569", mono=True, anchor="end"))
    svg.append(text(324, 706, "9", size=9.5, weight="700", fill="#475569", mono=True, anchor="start"))
    svg.append(text(618, 706, "0", size=9.5, weight="700", fill="#475569", mono=True, anchor="end"))

    svg.append(rect(40, 712, 76, 34, fill="#FCE7F3", stroke="#BE185D", sw=1.2, rx=4))
    svg.append(text(78, 728, "Sign (1b)", size=10.5, weight="700", fill="#9D174D"))
    svg.append(text(78, 741, "0:+  1:-", size=9.0, weight="500", fill="#9D174D", mono=True))

    svg.append(rect(118, 712, 196, 34, fill="#E0F2FE", stroke="#0369A1", sw=1.2, rx=4))
    svg.append(text(216, 728, "Exponent (6b)", size=10.5, weight="700", fill="#075985"))
    svg.append(text(216, 741, "Max Finite: 0x3E | NaN: 0x3F", size=9.0, weight="500", fill="#0369A1", mono=True))

    svg.append(rect(316, 712, 308, 34, fill="#DCFCE7", stroke="#15803D", sw=1.2, rx=4))
    svg.append(text(470, 728, "Mantissa / Fraction (10b)", size=10.5, weight="700", fill="#166534"))
    svg.append(text(470, 741, "+1b Implicit Leading 1 (23b Aligned Internal Precision)", size=9.0, weight="500", fill="#15803D"))

    svg.append(rect(658, 666, 698, 94, fill="#F8FAFC", stroke="#CBD5E1", sw=1.2, rx=8))
    svg.append(text(676, 688, "Visual Legend & Architectural Notes", size=12, weight="700", fill="#0F172A", anchor="start"))

    svg.append(rect(676, 702, 18, 14, fill="url(#grad-compute)", stroke="#3B6E9C", sw=1.1, rx=3))
    svg.append(text(702, 713, "Arithmetic / Compute", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append(rect(846, 702, 18, 14, fill="url(#grad-storage)", stroke="#467A59", sw=1.1, rx=3))
    svg.append(text(872, 713, "Pipeline Regs (R1-R3)", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append(rect(1022, 702, 18, 14, fill="url(#grad-io)", stroke="#65528F", sw=1.1, rx=3))
    svg.append(text(1048, 713, "Stream Handshake I/O", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append(rect(1196, 702, 18, 14, fill="url(#grad-control)", stroke="#A85D34", sw=1.1, rx=3))
    svg.append(text(1222, 713, "FSM / Stall Ctrl", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append(path_arrow("M 676 736 L 710 736", color="#1E293B", sw=2.2, marker="arr-dark"))
    svg.append(text(718, 740, "Mantissa Main Datapath", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append(path_arrow("M 874 736 L 908 736", color="#0E7490", sw=1.7, marker="arr-exp"))
    svg.append(text(916, 740, "Exponent / Shift / Round", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append(path_arrow("M 1074 736 L 1108 736", color="#B45309", sw=1.5, marker="arr-exc"))
    svg.append(text(1116, 740, "NaN Bypass", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append(path_arrow("M 1200 736 L 1234 736", color="#7C3AED", sw=1.4, marker="arr-ctrl", dash="4,3"))
    svg.append(text(1242, 740, "Stall / Enable", size=10.5, weight="500", fill="#1E293B", anchor="start"))

    svg.append("</svg>")
    return "\n".join(svg)


if __name__ == "__main__":
    out_path = Path(__file__).resolve().parent / "architecture.svg"
    out_path.write_text(build(), encoding="utf-8")
    print(f"Wrote {out_path}")
