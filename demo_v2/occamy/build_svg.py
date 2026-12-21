#!/usr/bin/env python3
"""Generate publication-grade v2 architecture SVG for Occamy / OpenTitan spi_host_core."""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1460, 840
FONT = "'Inter', 'Helvetica Neue', Arial, 'Liberation Sans', sans-serif"
MONO = "'JetBrains Mono', 'Fira Code', Consolas, 'Liberation Mono', monospace"


class SvgBuilder:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.elems: list[str] = []

    def add(self, s: str):
        self.elems.append(s)

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str = "#FFFFFF",
        stroke: str = "none",
        sw: float = 1.4,
        rx: float = 6,
        dash: str = "",
        opacity: float = 1.0,
        shadow: bool = False,
    ):
        if shadow:
            self.add(
                f'<rect x="{x + 2}" y="{y + 3}" width="{w}" height="{h}" rx="{rx}" '
                f'fill="#0F172A" fill-opacity="0.055"/>'
            )
        da = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' fill-opacity="{opacity}"' if opacity < 1.0 else ""
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke != "none" else ""
        self.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}"{op}{st}{da}/>'
        )

    def text(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 12,
        weight: str = "600",
        fill: str = "#0F172A",
        anchor: str = "middle",
        mono: bool = False,
        italic: bool = False,
    ):
        ff = MONO if mono else FONT
        fs = ' font-style="italic"' if italic else ""
        self.add(
            f'<text x="{x}" y="{y}" font-family="{ff}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{fs}>'
            f"{escape(content)}</text>"
        )

    def pill_label(
        self,
        x: float,
        y: float,
        content: str,
        size: float = 10,
        weight: str = "600",
        fill: str = "#1E293B",
        bg: str = "#FFFFFF",
        border: str = "none",
        pad_x: float = 5.5,
        mono: bool = False,
    ):
        char_w = size * (0.60 if mono else 0.56)
        bw = len(content) * char_w + pad_x * 2
        bh = size + 6
        bx = x - bw / 2
        by = y - size + 1
        st = f' stroke="{border}" stroke-width="0.9"' if border != "none" else ""
        self.add(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
            f'rx="3.5" fill="{bg}" fill-opacity="0.96"{st}/>'
        )
        self.text(x, y, content, size=size, weight=weight, fill=fill, anchor="middle", mono=mono)

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        stroke: str = "#1E293B",
        sw: float = 1.8,
        dash: str = "",
        marker_end: str = "",
        marker_start: str = "",
    ):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{marker_end})"' if marker_end else ""
        ms = f' marker-start="url(#{marker_start})"' if marker_start else ""
        self.add(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="round"{da}{ms}{me}/>'
        )

    def path(
        self,
        d: str,
        stroke: str = "#1E293B",
        sw: float = 1.8,
        fill: str = "none",
        dash: str = "",
        marker_end: str = "",
        marker_start: str = "",
        opacity: float = 1.0,
    ):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{marker_end})"' if marker_end else ""
        ms = f' marker-start="url(#{marker_start})"' if marker_start else ""
        op = f' fill-opacity="{opacity}"' if opacity < 1.0 and fill != "none" else ""
        self.add(
            f'<path d="{d}" fill="{fill}"{op} stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linejoin="round" stroke-linecap="round"{da}{ms}{me}/>'
        )

    def step_badge(self, cx: float, cy: float, num: int, fill: str = "#1E293B"):
        self.add(
            f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="{fill}" '
            f'stroke="#FFFFFF" stroke-width="1.4"/>'
        )
        self.text(cx, cy + 3.8, str(num), size=11, weight="700", fill="#FFFFFF")

    def fifo_glyph(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        slots: int = 4,
        stroke: str = "#467A59",
        tint: str = "#DCFCE7",
    ):
        self.rect(x, y, w, h, fill="#FFFFFF", stroke=stroke, sw=1.3, rx=3)
        step = w / slots
        self.rect(x + step, y + 2, step * 2, h - 4, fill=tint, stroke="none", rx=1)
        for i in range(1, slots):
            xx = x + i * step
            self.line(xx, y + 1.5, xx, y + h - 1.5, stroke=stroke, sw=1.1)

    def io_pad(self, cx: float, cy: float, color: str = "#65528F"):
        self.rect(cx - 5.5, cy - 5.5, 11, 11, fill="#EDE9FE", stroke=color, sw=1.5, rx=2.5)
        self.rect(cx - 2.2, cy - 2.2, 4.4, 4.4, fill=color, stroke="none", rx=1)

    def width_slash(self, cx: float, cy: float, label: str, color: str = "#1E293B", above: bool = True):
        self.line(cx - 4, cy + 5, cx + 4, cy - 5, stroke=color, sw=1.4)
        ty = cy - 9 if above else cy + 17
        self.text(cx, ty, label, size=9.5, weight="700", fill=color, mono=True)

    def build(self) -> str:
        defs = """  <defs>
    <linearGradient id="grad_compute" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F2F8FF"/>
      <stop offset="100%" stop-color="#DCEBFA"/>
    </linearGradient>
    <linearGradient id="grad_storage" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F2FBF0"/>
      <stop offset="100%" stop-color="#DCF0D6"/>
    </linearGradient>
    <linearGradient id="grad_control" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFF7F2"/>
      <stop offset="100%" stop-color="#FBE2CF"/>
    </linearGradient>
    <linearGradient id="grad_periph" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F9F6FE"/>
      <stop offset="100%" stop-color="#E9E0FA"/>
    </linearGradient>
    <linearGradient id="grad_bus" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="100%" stop-color="#E2E8F0"/>
    </linearGradient>
    <marker id="arr_tx" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#1D4ED8"/>
    </marker>
    <marker id="arr_rx" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#0E7490"/>
    </marker>
    <marker id="arr_cmd" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#B45309"/>
    </marker>
    <marker id="arr_ctrl" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#7C3AED"/>
    </marker>
    <marker id="arr_dark" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#1E293B"/>
    </marker>
  </defs>"""
        body = "\n  ".join(self.elems)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}">\n'
            f'  <rect x="0" y="0" width="{self.w}" height="{self.h}" fill="#FFFFFF"/>\n'
            f"{defs}\n  {body}\n</svg>\n"
        )


def generate():
    s = SvgBuilder(W, H)

    # =========================================================================
    # LAYER 1 (BACKGROUND ZONES & MAIN CONTAINERS — drawn first so arrows stay 100% crisp!)
    # =========================================================================
    s.rect(204, 38, 1050, 712, fill="#F8FAFC", stroke="#CBD5E1", sw=1.6, rx=11, shadow=True)
    s.text(
        226,
        66,
        "Occamy Quad-SPI Host Core — Symmetric TX/RX Streaming & Multi-Mode Shift Architecture",
        size=15.5,
        weight="700",
        fill="#0F172A",
        anchor="start",
    )
    s.rect(1030, 49, 206, 24, fill="#EDE9FE", stroke="#8B5CF6", sw=1.0, rx=12)
    s.text(1133, 65, "Standard 1x | Dual 2x | Quad 4x", size=10, weight="700", fill="#5B21B6")

    # Zone 1: Word/Byte Packing & Command Config (x=220..542)
    s.rect(220, 86, 322, 650, fill="#F1F5F9", stroke="#CBD5E1", sw=1.1, rx=8, opacity=0.75)
    s.text(381, 106, "STAGE 1 · WORD/BYTE PACKING & CONFIG", size=10.5, weight="700", fill="#334155")

    # Zone 2: Transaction FSM & Timing Control (x=562..884)
    s.rect(562, 86, 322, 650, fill="#FFF7ED", stroke="#FED7AA", sw=1.1, rx=8, opacity=0.65)
    s.text(723, 106, "STAGE 2 · PROTOCOL FSM & TIMING CTRL", size=10.5, weight="700", fill="#7C2D12")

    # Zone 3: Multi-Mode Serial Shift Engine (x=904..1238)
    s.rect(904, 86, 334, 650, fill="#EFF6FF", stroke="#BFDBFE", sw=1.1, rx=8, opacity=0.70)
    s.text(1071, 106, "STAGE 3 · MULTI-MODE SHIFT ENGINE", size=10.5, weight="700", fill="#1E3A8A")

    # =========================================================================
    # LAYER 2 (MODULE CARDS & INTERNAL MICRO-GLYPHS)
    # =========================================================================
    # --- Left Side: Host Queues & Status ---
    # 1. Host TX Queue (centered at y=197 to align horizontally with TX pipeline!)
    s.rect(24, 152, 138, 88, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=7, shadow=True)
    s.text(93, 175, "Host TX Queue", size=12.5, weight="700", fill="#3B0764")
    s.text(93, 193, "32-bit TX Word", size=10, weight="600", fill="#475569")
    s.text(93, 208, "+ 4-bit Byte Enable", size=9.5, weight="500", fill="#64748B")
    s.fifo_glyph(57, 217, 72, 13, slots=4, stroke="#65528F", tint="#EDE9FE")

    # 2. Host Command Queue
    s.rect(24, 314, 138, 98, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=7, shadow=True)
    s.text(93, 338, "Command Queue", size=12.5, weight="700", fill="#3B0764")
    s.text(93, 356, "CSID + Segment", size=10, weight="600", fill="#475569")
    s.text(93, 372, "+ Config Options", size=10, weight="500", fill="#64748B")
    s.fifo_glyph(57, 384, 72, 13, slots=4, stroke="#65528F", tint="#EDE9FE")

    # 3. Host Status Regs
    s.rect(24, 446, 138, 68, fill="#FFF7ED", stroke="#D97706", sw=1.3, rx=7, shadow=True)
    s.text(93, 470, "Host Status Regs", size=12, weight="700", fill="#7C2D12")
    s.text(93, 488, "Active | TX/RX Stall", size=9.5, weight="600", fill="#9A3412", mono=True)

    # 4. Host RX Queue (centered at y=628 to align horizontally with RX return pipeline!)
    s.rect(24, 584, 138, 88, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=7, shadow=True)
    s.text(93, 607, "Host RX Queue", size=12.5, weight="700", fill="#3B0764")
    s.text(93, 625, "32-bit Packed Word", size=10, weight="600", fill="#475569")
    s.text(93, 640, "Decoupled Stream", size=9.5, weight="500", fill="#64748B")
    s.fifo_glyph(57, 649, 72, 13, slots=4, stroke="#65528F", tint="#EDE9FE")

    # --- Stage 1 Modules ---
    # 1A. TX Byte Select & Unpacker (x=234, y=120, w=294, h=148)
    s.rect(234, 120, 294, 148, fill="url(#grad_storage)", stroke="#467A59", sw=1.5, rx=7, shadow=True)
    s.step_badge(254, 140, 2, fill="#1D4ED8")
    s.text(390, 142, "TX Byte Select & Unpacker", size=13, weight="700", fill="#14532D")
    s.text(390, 159, "32b Word + 4b BE -> 8b Valid Byte Stream", size=9.5, weight="500", fill="#334155")

    s.rect(246, 172, 70, 50, fill="#FFFFFF", stroke="#467A59", sw=1.1, rx=4)
    s.text(281, 193, "Byte+BE", size=10, weight="700", fill="#14532D")
    s.text(281, 209, "4 x 9-bit", size=9.5, weight="600", fill="#475569", mono=True)

    s.rect(336, 168, 92, 58, fill="#FFFFFF", stroke="#467A59", sw=1.2, rx=4)
    s.text(382, 184, "Unpack FIFO", size=9.5, weight="700", fill="#14532D")
    s.fifo_glyph(348, 191, 68, 16, slots=4, stroke="#467A59", tint="#DCFCE7")
    s.text(382, 220, "36b -> 9b", size=9.5, weight="600", fill="#166534", mono=True)

    s.rect(446, 172, 70, 50, fill="#EFF6FF", stroke="#3B6E9C", sw=1.2, rx=4)
    s.text(481, 192, "BE Filter", size=10, weight="700", fill="#1E3A8A")
    s.text(481, 208, "BE=0 Drain", size=9.5, weight="600", fill="#475569")

    s.text(381, 253, "Auto-drains disabled bytes; clears on TX Flush", size=9.5, weight="500", fill="#334155", italic=True)

    # 1B. Command Config Latch & Clock Divider (x=234, y=296, w=294, h=202)
    s.rect(234, 296, 294, 202, fill="url(#grad_control)", stroke="#A85D34", sw=1.5, rx=7, shadow=True)
    s.step_badge(254, 316, 1, fill="#B45309")
    s.text(390, 318, "Command Latch & Clock Divider", size=13, weight="700", fill="#7C2D12")
    s.text(390, 335, "Per-Segment Protocol & Timing Registers", size=9.5, weight="500", fill="#78350F")

    s.rect(246, 346, 270, 74, fill="#FFFFFF", stroke="#D97706", sw=1.1, rx=5)
    s.text(381, 364, "Segment: CSID | Speed[1:0] | Rd/Wr | Len[8:0] | CSAAT", size=9.5, weight="700", fill="#7C2D12")
    s.line(256, 372, 506, 372, stroke="#FDE68A", sw=1.0)
    s.text(381, 389, "ConfigOpts: CPOL | CPHA | Full-Cycle Sample", size=9.5, weight="600", fill="#78350F")
    s.text(381, 406, "CSN Delays: 4b Lead | 4b Trail | 4b Idle", size=9.5, weight="500", fill="#92400E")

    s.rect(246, 430, 270, 56, fill="#FFFBEB", stroke="#D97706", sw=1.2, rx=5)
    s.text(381, 451, "16-bit Programmable Clock Divider", size=11, weight="700", fill="#78350F")
    s.text(381, 470, "clkdiv[15:0] Down-Counter -> FSM Tick Enable", size=9.5, weight="600", fill="#92400E", mono=True)

    # 1C. RX Byte Merge & Packer (x=234, y=546, w=294, h=156)
    s.rect(234, 546, 294, 156, fill="url(#grad_storage)", stroke="#467A59", sw=1.5, rx=7, shadow=True)
    s.step_badge(254, 566, 6, fill="#0E7490")
    s.text(390, 568, "RX Byte Merge & Packer", size=13, weight="700", fill="#14532D")
    s.text(390, 585, "8b RX Byte + Last Flag -> 32b Aligned Word", size=9.5, weight="500", fill="#334155")

    s.rect(430, 600, 86, 56, fill="#ECFEFF", stroke="#0E7490", sw=1.2, rx=4)
    s.text(473, 622, "Zero-Pad Fill", size=10, weight="700", fill="#0E7490")
    s.text(473, 638, "on Last Byte", size=9.5, weight="600", fill="#334155")

    s.rect(314, 598, 96, 60, fill="#FFFFFF", stroke="#467A59", sw=1.2, rx=4)
    s.text(362, 614, "Pack FIFO", size=10, weight="700", fill="#14532D")
    s.fifo_glyph(328, 621, 68, 16, slots=4, stroke="#467A59", tint="#CFFAFE")
    s.text(362, 650, "8b -> 32b", size=9.5, weight="600", fill="#166534", mono=True)

    s.rect(244, 604, 50, 48, fill="#FFFFFF", stroke="#467A59", sw=1.1, rx=4)
    s.text(269, 625, "32-bit", size=9.5, weight="700", fill="#14532D", mono=True)
    s.text(269, 640, "Word", size=9.5, weight="600", fill="#475569")

    s.text(381, 686, "Pads sub-word tail bytes with 0x00 to 32b boundary", size=9.5, weight="500", fill="#334155", italic=True)

    # --- Stage 2: SPI Protocol & Timing FSM (x=576..870, y=246..588) ---
    s.rect(576, 246, 294, 342, fill="url(#grad_control)", stroke="#A85D34", sw=1.6, rx=8, shadow=True)
    s.step_badge(598, 268, 3, fill="#A85D34")
    s.text(732, 270, "SPI Protocol & Timing FSM", size=13.5, weight="700", fill="#7C2D12")
    s.text(732, 287, "Central Sequencer & Backpressure Freeze", size=10, weight="500", fill="#78350F")

    s.rect(590, 298, 266, 92, fill="#FFFFFF", stroke="#D97706", sw=1.2, rx=5)
    s.text(723, 316, "8-State Transaction Sequencer", size=11, weight="700", fill="#7C2D12")
    s.text(723, 333, "Idle -> CSBSwitch / Lead -> ClkLow <-> ClkHigh", size=9.5, weight="600", fill="#334155", mono=True)
    s.text(723, 348, "-> IdleCSBActive (CSAAT) / Trail -> WaitIdle", size=9.5, weight="600", fill="#475569", mono=True)
    s.rect(602, 358, 242, 23, fill="#FEF3C7", stroke="#F59E0B", sw=1.0, rx=4)
    s.text(723, 373, "Pre-Stall & Actual Dual-State Freeze", size=9.5, weight="700", fill="#92400E")

    s.rect(590, 400, 266, 82, fill="#FFFFFF", stroke="#D97706", sw=1.2, rx=5)
    s.text(723, 419, "Dynamic Bit, Byte & CSN Timers", size=11, weight="700", fill="#7C2D12")
    s.text(723, 437, "9-bit Byte Counter  |  3-bit Bit Counter", size=9.5, weight="600", fill="#334155")
    s.text(723, 453, "Step Size: -1 (Std) / -2 (Dual) / -4 (Quad)", size=9.5, weight="600", fill="#0E7490", mono=True)
    s.text(723, 469, "4-bit Lead, Trail & Idle Guard Timers", size=9.5, weight="500", fill="#64748B")

    s.rect(590, 492, 266, 82, fill="#FFFFFF", stroke="#D97706", sw=1.2, rx=5)
    s.text(723, 511, "Waveform & Stall Control Logic", size=11, weight="700", fill="#7C2D12")
    s.text(723, 529, "CPOL/CPHA SCK Gen  |  CSB[NumCS] Decode", size=9.5, weight="600", fill="#334155")
    s.text(723, 545, "1- or 2-Stage Delayed Sample Strobe", size=9.5, weight="500", fill="#475569")
    s.text(723, 561, "Halts clocks on TX Empty or RX Full Stall", size=9.5, weight="600", fill="#6D28D9")

    # --- Stage 3 Modules ---
    # 3A. Top Card: 8-bit Multi-Mode Serial Shift Register (x=918, y=120, w=306, h=248)
    s.rect(918, 120, 306, 248, fill="url(#grad_compute)", stroke="#3B6E9C", sw=1.5, rx=7, shadow=True)
    s.step_badge(938, 140, 4, fill="#1E3A8A")
    s.text(1080, 142, "8-bit Multi-Mode Shift Register", size=13, weight="700", fill="#0F172A")
    s.text(1080, 159, "Unbuffered TX Load + 1b / 2b / 4b Serial Shift", size=9.5, weight="500", fill="#334155")

    # 8-Bit Segmented Shift Register Array Glyph [7..0] centered at y=197!
    s.rect(934, 176, 200, 42, fill="#FFFFFF", stroke="#1E3A8A", sw=1.4, rx=4)
    for b in range(8):
        bx = 934 + b * 25
        bit_num = 7 - b
        if b > 0:
            s.line(bx, 176, bx, 218, stroke="#93C5FD", sw=1.1)
        if bit_num >= 4:
            s.rect(bx + 1.5, 177.5, 22, 39, fill="#DBEAFE", stroke="none", rx=2)
        s.text(bx + 12.5, 194, f"b{bit_num}", size=10, weight="700", fill="#1E3A8A", mono=True)
        s.text(bx + 12.5, 210, "Q", size=9, weight="600", fill="#64748B", mono=True)

    # TX Output Speed MUX Trapezoid (x=1156..1188, y=166..230)
    s.path(
        "M 1156 166 L 1188 178 L 1188 218 L 1156 230 Z",
        stroke="#1D4ED8",
        sw=1.5,
        fill="#FFFFFF",
    )
    s.text(1172, 195, "TX", size=9.5, weight="700", fill="#1D4ED8")
    s.text(1172, 208, "MUX", size=9.5, weight="700", fill="#1D4ED8")

    # RX Bit Shift-In Combiner sub-box (x=934, y=238, w=254, h=86 -> roomy 3-line layout, zero edge clipping!)
    s.rect(934, 238, 254, 86, fill="#FFFFFF", stroke="#3B6E9C", sw=1.2, rx=5)
    s.text(1061, 256, "Speed-Selectable Left-Shift Merger", size=10.5, weight="700", fill="#1E3A8A")
    s.text(1061, 274, "Std (1x):  {sr[6:0], SD[1] (MISO)}", size=9.5, weight="600", fill="#334155", mono=True)
    s.text(1061, 291, "Dual (2x): {sr[5:0], SD[1:0]}", size=9.5, weight="600", fill="#334155", mono=True)
    s.text(1061, 308, "Quad (4x): {sr[3:0], SD[3:0]}", size=9.5, weight="700", fill="#0E7490", mono=True)

    s.text(1061, 351, "Direct Load/Unload Handshake with FSM", size=9.5, weight="500", fill="#334155", italic=True)

    # 3B. Bottom Card: Pin Sampler & 9-bit RX Stage Buffer (x=918, y=472, w=306, h=232)
    s.rect(918, 472, 306, 232, fill="url(#grad_compute)", stroke="#3B6E9C", sw=1.5, rx=7, shadow=True)
    s.text(1071, 495, "RX Pin Sampler & 9-bit Stage Buffer", size=12.5, weight="700", fill="#0F172A")

    s.rect(1078, 510, 134, 110, fill="#FFFFFF", stroke="#0E7490", sw=1.2, rx=5)
    s.text(1145, 530, "4b Sample Reg", size=10.5, weight="700", fill="#0E7490")
    s.text(1145, 546, "sd_i_q[3:0]", size=9.5, weight="600", fill="#475569", mono=True)
    s.line(1090, 556, 1200, 556, stroke="#CFFAFE", sw=1.0)
    s.text(1145, 574, "Cycle Select MUX", size=10, weight="700", fill="#1E3A8A")
    s.text(1145, 590, "0: Half-Cyc (Latched)", size=9.5, weight="500", fill="#334155")
    s.text(1145, 605, "1: Full-Cyc (Direct)", size=9.5, weight="500", fill="#334155")

    s.rect(930, 554, 134, 108, fill="url(#grad_storage)", stroke="#467A59", sw=1.3, rx=5)
    s.text(997, 575, "9-bit RX Buffer", size=11, weight="700", fill="#14532D")
    s.text(997, 592, "{Last, Byte[7:0]}", size=9.5, weight="700", fill="#166534", mono=True)
    s.text(997, 611, "Decouples 3-Way", size=9.5, weight="500", fill="#334155")
    s.text(997, 626, "FSM / SR / Merge", size=9.5, weight="500", fill="#334155")
    s.text(997, 641, "Flow Control", size=9.5, weight="500", fill="#334155")

    s.text(1071, 688, "Captures Cmd-End tag as Last-Byte indicator", size=9.5, weight="500", fill="#334155", italic=True)

    # --- Right Side: Quad-SPI Physical Pads & Mode Table ---
    s.rect(1278, 120, 158, 444, fill="url(#grad_periph)", stroke="#65528F", sw=1.5, rx=8, shadow=True)
    s.step_badge(1300, 142, 5, fill="#65528F")
    s.text(1364, 144, "Quad-SPI Pads", size=13, weight="700", fill="#3B0764")
    s.text(1357, 161, "Off-Chip Physical Bus", size=9.5, weight="500", fill="#475569")

    # SD[3:0] Tri-State Transceiver Box (x=1290, y=178, w=134, h=186)
    s.rect(1290, 178, 134, 186, fill="#FFFFFF", stroke="#65528F", sw=1.2, rx=6)
    s.text(1357, 196, "SD[3:0] Tri-State I/O", size=10.5, weight="700", fill="#3B0764")

    # Outbound Tri-State Driver Triangle (pointing right at y=224)
    s.path("M 1326 208 L 1362 224 L 1326 240 Z", stroke="#1D4ED8", sw=1.5, fill="#DBEAFE")
    s.text(1338, 228, "OE", size=8.5, weight="700", fill="#1E3A8A")

    # Inbound Input Buffer Triangle (pointing left at y=306)
    s.path("M 1362 290 L 1326 306 L 1362 322 Z", stroke="#0E7490", sw=1.5, fill="#CFFAFE")
    # Label placed cleanly to the right of x=1300 OE track so zero line overlap!
    s.text(1364, 350, "IO0..IO3 (MOSI/MISO)", size=9, weight="600", fill="#475569")

    # Bottom-Right Companion Card: SPI Transfer Modes
    s.rect(1278, 582, 158, 168, fill="#FFFFFF", stroke="#CBD5E1", sw=1.3, rx=7, shadow=True)
    s.rect(1278, 582, 158, 25, fill="#F1F5F9", stroke="none", rx=7)
    s.text(1357, 599, "SPI Transfer Modes", size=10.5, weight="700", fill="#0F172A")
    s.line(1278, 607, 1436, 607, stroke="#CBD5E1", sw=1.0)

    modes = [
        ("Standard", "1b/cyc Full-Duplex"),
        ("Dual SPI", "2b/cyc Half-Duplex"),
        ("Quad SPI", "4b/cyc Half-Duplex"),
        ("Dummy", "SCK Pulses Only"),
    ]
    for idx, (m_name, m_desc) in enumerate(modes):
        my = 627 + idx * 33
        if idx > 0:
            s.line(1286, my - 17, 1428, my - 17, stroke="#F1F5F9", sw=1.0)
        s.text(1288, my - 3, m_name, size=10, weight="700", fill="#1E293B", anchor="start")
        s.text(1288, my + 11, m_desc, size=9.5, weight="500", fill="#475569", anchor="start")

    # =========================================================================
    # LAYER 3 (ALL ARROWS, BUSES, PADS & PILL LABELS — rendered crisp on top!)
    # =========================================================================
    # Host <-> Stage 1 Streams
    s.line(162, 197, 232, 197, stroke="#1D4ED8", sw=2.4, marker_end="arr_tx")
    s.width_slash(190, 197, "36b", color="#1D4ED8", above=True)
    s.text(186, 217, "Valid/Ready", size=9, weight="500", fill="#475569")

    s.line(162, 362, 232, 362, stroke="#B45309", sw=2.3, marker_end="arr_cmd")
    s.text(190, 350, "Cmd + En", size=9.5, weight="700", fill="#B45309")
    s.text(186, 380, "Valid/Ready", size=9, weight="500", fill="#475569")

    s.line(234, 628, 164, 628, stroke="#0E7490", sw=2.4, marker_end="arr_rx")
    s.width_slash(194, 628, "32b", color="#0E7490", above=True)
    s.text(190, 648, "Valid/Ready", size=9, weight="500", fill="#475569")

    # Internal Stage 1 arrows
    s.line(316, 197, 334, 197, stroke="#1D4ED8", sw=1.6, marker_end="arr_tx")
    s.line(428, 197, 444, 197, stroke="#1D4ED8", sw=1.6, marker_end="arr_tx")
    s.line(430, 628, 412, 628, stroke="#0E7490", sw=1.6, marker_end="arr_rx")
    s.line(314, 628, 296, 628, stroke="#0E7490", sw=1.6, marker_end="arr_rx")

    # Stage 1 (Cmd Latch & ClkDiv) -> Stage 2 (FSM)
    s.line(528, 382, 574, 382, stroke="#B45309", sw=1.9, marker_end="arr_cmd")
    s.text(551, 372, "Opts", size=9.5, weight="700", fill="#B45309")
    s.line(528, 456, 574, 456, stroke="#B45309", sw=1.9, marker_end="arr_cmd")
    s.text(551, 446, "Tick", size=9.5, weight="700", fill="#B45309")

    # FSM -> Host Status Regs
    s.path(
        "M 576 522 L 194 522 Q 186 522 186 514 L 186 488 Q 186 480 178 480 L 164 480",
        stroke="#7C3AED",
        sw=1.6,
        dash="5,3",
        marker_end="arr_ctrl",
    )
    s.pill_label(381, 525, "Active, TX Stall & RX Stall Status", size=9.5, weight="600", fill="#6D28D9", bg="#F8FAFC")

    # Straight Laser-Aligned TX Byte Highway (y=197 from Stage 1 straight into 8-bit Shift Reg!)
    s.line(528, 197, 932, 197, stroke="#1D4ED8", sw=2.4, marker_end="arr_tx")
    s.pill_label(
        723,
        177,
        "TX Byte Stream (8-bit Valid/Ready)",
        size=10,
        weight="700",
        fill="#1D4ED8",
        bg="#EFF6FF",
        border="#BFDBFE",
    )

    # TX Flush return line (y=227)
    s.path(
        "M 918 227 L 530 227",
        stroke="#7C3AED",
        sw=1.4,
        dash="4,3",
        marker_end="arr_ctrl",
    )
    s.pill_label(723, 229, "TX Flush (Discard Remainder on Cmd End)", size=9.5, weight="600", fill="#6D28D9", bg="#FFFFFF")

    # Internal Stage 3 Shift arrows
    s.line(1134, 197, 1154, 197, stroke="#1D4ED8", sw=1.9, marker_end="arr_tx")
    s.line(1034, 238, 1034, 220, stroke="#0E7490", sw=1.6, marker_end="arr_rx")

    # FSM -> Stage 3 Controls
    s.path(
        "M 870 296 L 896 296 L 896 332 L 916 332",
        stroke="#7C3AED",
        sw=1.6,
        dash="4,3",
        marker_end="arr_ctrl",
    )
    s.pill_label(894, 280, "Load/Shift/Speed", size=9.5, weight="600", fill="#6D28D9", bg="#FFF7ED")

    s.line(870, 540, 916, 540, stroke="#7C3AED", sw=1.6, dash="4,3", marker_end="arr_ctrl")
    s.pill_label(893, 522, "Sample/Unload", size=9.5, weight="600", fill="#6D28D9", bg="#FFF7ED")

    # Stage 3 Vertical RX Bit & Shifted Byte paths
    s.path(
        "M 1206 510 L 1206 280 L 1190 280",
        stroke="#0E7490",
        sw=1.8,
        marker_end="arr_rx",
    )
    s.pill_label(1196, 362, "Next[3:0]", size=9.5, weight="700", fill="#0E7490", bg="#ECFEFF", border="#A5F3FC", mono=True)

    s.line(952, 324, 952, 552, stroke="#0E7490", sw=1.8, marker_end="arr_rx")
    s.pill_label(984, 528, "8b Shifted", size=9.5, weight="700", fill="#0E7490", bg="#ECFEFF", border="#A5F3FC")

    # Straight Laser-Aligned RX Byte Return Highway (y=628 from 9-bit RX Buffer straight to Stage 1!)
    s.line(930, 628, 530, 628, stroke="#0E7490", sw=2.4, marker_end="arr_rx")
    s.pill_label(
        723,
        631,
        "RX Byte Stream (8-bit Data + 1-bit Last, Valid/Ready)",
        size=10,
        weight="700",
        fill="#0E7490",
        bg="#ECFEFF",
        border="#A5F3FC",
    )

    # Stage 3 <-> Right Side Quad-SPI Pads
    s.path("M 1188 198 L 1230 198 L 1230 224 L 1324 224", stroke="#1D4ED8", sw=2.1, marker_end="arr_tx")
    s.width_slash(1254, 224, "4b", color="#1D4ED8", above=True)

    # Bidirectional Pad Node & Off-Chip Pin
    s.path("M 1362 224 L 1384 224 L 1384 265 L 1450 265", stroke="#1E293B", sw=2.2, marker_end="arr_dark")
    s.path("M 1384 265 L 1384 306 L 1364 306", stroke="#0E7490", sw=1.8)
    s.io_pad(1404, 265)

    # Inbound SD In [3:0] -> Stage 3 Sample Reg
    s.path(
        "M 1326 306 L 1264 306 L 1264 564 L 1214 564",
        stroke="#0E7490",
        sw=2.1,
        marker_end="arr_rx",
    )
    s.pill_label(1264, 496, "SD In [3:0]", size=9.5, weight="700", fill="#0E7490", bg="#ECFEFF", border="#A5F3FC", mono=True)

    # Direct Physical Timing & OE Corridor (y=388, 416, 444)
    # 1. SD Tri-State OE[3:0] routed along x=1298 left edge of SD box, completely clear of "IO0..IO3" text!
    s.path(
        "M 870 388 L 946 388 A 6 6 0 0 1 958 388 L 1200 388 A 6 6 0 0 1 1212 388 "
        "L 1258 388 A 6 6 0 0 1 1270 388 L 1298 388 L 1298 254 L 1344 254 L 1344 235",
        stroke="#7C3AED",
        sw=1.5,
        dash="4,3",
        marker_end="arr_ctrl",
    )
    s.pill_label(1075, 390, "SD Output Enable [3:0]", size=9.5, weight="600", fill="#6D28D9", bg="#EFF6FF")

    # 2. SCK Serial Clock Output (y=416)
    s.path(
        "M 870 416 L 946 416 A 6 6 0 0 1 958 416 L 1200 416 A 6 6 0 0 1 1212 416 "
        "L 1258 416 A 6 6 0 0 1 1270 416 L 1450 416",
        stroke="#B45309",
        sw=1.9,
        marker_end="arr_cmd",
    )
    s.io_pad(1404, 416)
    s.pill_label(1075, 418, "SCK (CPOL / CPHA Clock)", size=9.5, weight="700", fill="#B45309", bg="#FFFBEB", border="#FDE68A")
    s.text(1344, 405, "Serial Clock", size=9.5, weight="700", fill="#3B0764")

    # 3. CSB[NumCS-1:0] Chip Select Output (y=444 -> y=496)
    s.path(
        "M 870 444 L 946 444 A 6 6 0 0 1 958 444 L 1200 444 A 6 6 0 0 1 1212 444 "
        "L 1258 444 A 6 6 0 0 1 1270 444 L 1316 444 L 1316 496 L 1450 496",
        stroke="#B45309",
        sw=1.9,
        marker_end="arr_cmd",
    )
    s.io_pad(1404, 496)
    s.pill_label(1075, 446, "CSB[NumCS-1:0] (Active-Low)", size=9.5, weight="700", fill="#B45309", bg="#FFFBEB", border="#FDE68A")
    s.text(1357, 484, "Chip Select", size=9.5, weight="700", fill="#3B0764")
    s.text(1357, 520, "CSAAT Hold Capable", size=9.5, weight="500", fill="#475569")

    # =========================================================================
    # BOTTOM LEGEND BAR (x=24..1436, y=774..818)
    # =========================================================================
    s.rect(24, 774, 1412, 44, fill="#F8FAFC", stroke="#CBD5E1", sw=1.1, rx=7)
    s.text(42, 800, "LEGEND:", size=10.5, weight="700", fill="#0F172A", anchor="start")

    legend_boxes = [
        (110, "url(#grad_storage)", "#467A59", "Packer FIFO / Buffer"),
        (272, "url(#grad_control)", "#A85D34", "Protocol FSM / Div"),
        (426, "url(#grad_compute)", "#3B6E9C", "Shift & Sample Logic"),
        (592, "url(#grad_periph)", "#65528F", "Host Queues & Pads"),
    ]
    for lx, lfill, lstroke, ltxt in legend_boxes:
        s.rect(lx, 788, 18, 15, fill=lfill, stroke=lstroke, sw=1.2, rx=3)
        s.text(lx + 25, 800, ltxt, size=10, weight="600", fill="#334155", anchor="start")

    s.line(760, 796, 796, 796, stroke="#1D4ED8", sw=2.3, marker_end="arr_tx")
    s.text(803, 800, "TX Forward Stream", size=10, weight="700", fill="#1D4ED8", anchor="start")

    s.line(938, 796, 974, 796, stroke="#0E7490", sw=2.3, marker_end="arr_rx")
    s.text(981, 800, "RX Return Stream", size=10, weight="700", fill="#0E7490", anchor="start")

    s.line(1110, 796, 1146, 796, stroke="#B45309", sw=2.1, marker_end="arr_cmd")
    s.text(1153, 800, "Command & Clock", size=10, weight="700", fill="#B45309", anchor="start")

    s.line(1284, 796, 1318, 796, stroke="#7C3AED", sw=1.6, dash="4,3", marker_end="arr_ctrl")
    s.text(1325, 800, "Stall / Strobe", size=10, weight="600", fill="#6D28D9", anchor="start")

    out_path = Path(__file__).resolve().parent / "architecture.svg"
    out_path.write_text(s.build(), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    generate()
