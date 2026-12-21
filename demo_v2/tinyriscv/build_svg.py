#!/usr/bin/env python3
"""Generate publication-grade v2 architecture SVG for TinyRISCV SoC & RV32IM Core."""

from pathlib import Path
from xml.sax.saxutils import escape

W, H = 1480, 860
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
        pad_x: float = 5,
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
            f'rx="3.5" fill="{bg}" fill-opacity="0.94"{st}/>'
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

    def op_circle(
        self,
        cx: float,
        cy: float,
        r: float,
        symbol: str,
        fill: str = "#FFFFFF",
        stroke: str = "#3B6E9C",
        text_fill: str = "#0F172A",
        size: float = 11.5,
    ):
        self.add(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="1.4"/>'
        )
        self.text(cx, cy + size * 0.35, symbol, size=size, weight="700", fill=text_fill)

    def sram_glyph(self, x: float, y: float, w: float, h: float, color: str = "#467A59"):
        self.rect(x, y, w, h, fill="#FFFFFF", stroke=color, sw=1.0, rx=2.5)
        rows = 4
        step = h / rows
        for i in range(1, rows):
            yy = y + i * step
            self.line(x + 2, yy, x + w - 2, yy, stroke="#A7F3D0", sw=1.0)
        self.rect(x, y, w, step, fill="#DCFCE7", stroke="none", rx=2)

    def io_pad(self, cx: float, cy: float, color: str = "#65528F"):
        self.rect(cx - 5, cy - 5, 10, 10, fill="#EDE9FE", stroke=color, sw=1.4, rx=2)
        self.rect(cx - 2, cy - 2, 4, 4, fill=color, stroke="none", rx=1)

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
    <linearGradient id="grad_focus" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FFFBEB"/>
      <stop offset="100%" stop-color="#FDE68A"/>
    </linearGradient>
    <marker id="arr_dark" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#1E293B"/>
    </marker>
    <marker id="arr_blue" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#1D4ED8"/>
    </marker>
    <marker id="arr_teal" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#0E7490"/>
    </marker>
    <marker id="arr_ctrl" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#7C3AED"/>
    </marker>
    <marker id="arr_amber" viewBox="0 0 10 8" refX="8.5" refY="4" markerWidth="7" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0.5 0.8 L 9 4 L 0.5 7.2 L 2.3 4 Z" fill="#B45309"/>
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
    # ZOOM-IN PERSPECTIVE CONE (connecting left SoC Core to right Pipeline view)
    # =========================================================================
    s.add(
        '<polygon points="546,248 614,46 614,744 546,528" '
        'fill="#F59E0B" fill-opacity="0.085"/>'
    )

    # =========================================================================
    # LEFT PANEL: TinyRISCV SoC Fabric (x=104..558, y=46..744)
    # =========================================================================
    s.rect(104, 46, 454, 698, fill="#F4F7FA", stroke="#CBD5E1", sw=1.5, rx=10, shadow=True)
    s.text(120, 73, "TinyRISCV SoC Architecture", size=15, weight="700", fill="#0F172A", anchor="start")
    s.text(120, 91, "Single-Bus MCU Fabric & Peripherals", size=10.5, weight="500", fill="#475569", anchor="start")

    # --- Central Vertical RIB Bus Matrix Spine (x=276..342, w=66, y=108..692) ---
    s.rect(276, 108, 66, 584, fill="url(#grad_bus)", stroke="#475569", sw=1.6, rx=7, shadow=True)
    # Subtle Xbar diagonal glyphs inside RIB spine
    for gy in (135, 195, 555, 615):
        s.line(288, gy, 330, gy + 32, stroke="#CBD5E1", sw=1.1)
        s.line(330, gy, 288, gy + 32, stroke="#CBD5E1", sw=1.1)
        s.line(288, gy + 16, 330, gy + 16, stroke="#E2E8F0", sw=1.0)

    # Clean horizontal spine nameplate with generous padding
    s.rect(280, 304, 58, 186, fill="#FFFFFF", stroke="#CBD5E1", sw=1.0, rx=5, opacity=0.95)
    s.text(309, 327, "RIB", size=13, weight="700", fill="#0F172A")
    s.text(309, 344, "Bus", size=12.5, weight="700", fill="#0F172A")
    s.text(309, 361, "Matrix", size=12.5, weight="700", fill="#0F172A")
    s.line(287, 372, 331, 372, stroke="#CBD5E1", sw=1.0)
    s.text(309, 389, "4M x 6S", size=10.5, weight="700", fill="#1E293B", mono=True)
    s.text(309, 406, "32-bit", size=10, weight="600", fill="#334155", mono=True)
    s.text(309, 427, "Addr", size=9.5, weight="500", fill="#475569")
    s.text(309, 441, "[31:28]", size=9.5, weight="600", fill="#475569", mono=True)
    s.text(309, 461, "Priority", size=9.5, weight="600", fill="#64748B")
    s.text(309, 475, "Arbiter", size=9.5, weight="600", fill="#64748B")

    # --- Left Column: 6 Slaves (x=118..252, w=134) ---
    # 1. Code ROM (S0)
    s.rect(118, 110, 134, 84, fill="url(#grad_storage)", stroke="#467A59", sw=1.4, rx=6, shadow=True)
    s.sram_glyph(220, 120, 24, 28, color="#467A59")
    s.text(168, 133, "Code ROM", size=12.5, weight="700", fill="#14532D")
    s.text(168, 151, "16 KB (4K x 32b)", size=10, weight="500", fill="#334155")
    s.pill_label(185, 178, "S0: 0x0000_0000", size=9.5, weight="600", fill="#166534", bg="#FFFFFF", border="#BBF7D0", mono=True)
    s.line(254, 152, 274, 152, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")

    # 2. Data RAM (S1)
    s.rect(118, 206, 134, 84, fill="url(#grad_storage)", stroke="#467A59", sw=1.4, rx=6, shadow=True)
    s.sram_glyph(220, 216, 24, 28, color="#467A59")
    s.text(168, 229, "Data RAM", size=12.5, weight="700", fill="#14532D")
    s.text(168, 247, "16 KB (4K x 32b)", size=10, weight="500", fill="#334155")
    s.pill_label(185, 274, "S1: 0x1000_0000", size=9.5, weight="600", fill="#166534", bg="#FFFFFF", border="#BBF7D0", mono=True)
    s.line(254, 248, 274, 248, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")

    # 3. UART (S3)
    s.rect(118, 312, 134, 84, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=6, shadow=True)
    s.text(185, 335, "UART", size=12.5, weight="700", fill="#3B0764")
    s.text(185, 353, "115200 Baud TX/RX", size=10, weight="500", fill="#475569")
    s.pill_label(185, 380, "S3: 0x3000_0000", size=9.5, weight="600", fill="#581C87", bg="#FFFFFF", border="#DDD6FE", mono=True)
    s.line(254, 354, 274, 354, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")
    s.line(54, 345, 116, 345, stroke="#475569", sw=1.6, marker_end="arr_dark")
    s.line(116, 363, 54, 363, stroke="#475569", sw=1.6, marker_end="arr_dark")
    s.io_pad(104, 345)
    s.io_pad(104, 363)
    s.text(48, 348, "RX", size=10, weight="600", fill="#334155", anchor="end", mono=True)
    s.text(48, 367, "TX", size=10, weight="600", fill="#334155", anchor="end", mono=True)

    # 4. GPIO (S4)
    s.rect(118, 408, 134, 84, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=6, shadow=True)
    s.text(185, 431, "GPIO", size=12.5, weight="700", fill="#3B0764")
    s.text(185, 449, "2-Pin Tri-State I/O", size=10, weight="500", fill="#475569")
    s.pill_label(185, 476, "S4: 0x4000_0000", size=9.5, weight="600", fill="#581C87", bg="#FFFFFF", border="#DDD6FE", mono=True)
    s.line(254, 450, 274, 450, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")
    s.line(60, 450, 116, 450, stroke="#475569", sw=1.8, marker_start="arr_dark", marker_end="arr_dark")
    s.io_pad(104, 450)
    s.text(54, 446, "GPIO", size=10, weight="600", fill="#334155", anchor="end")
    s.text(54, 460, "[1:0]", size=9.5, weight="600", fill="#475569", anchor="end", mono=True)

    # 5. SPI Master (S5)
    s.rect(118, 504, 134, 84, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=6, shadow=True)
    s.text(185, 527, "SPI Master", size=12.5, weight="700", fill="#3B0764")
    s.text(185, 545, "Serial Shift Engine", size=10, weight="500", fill="#475569")
    s.pill_label(185, 572, "S5: 0x5000_0000", size=9.5, weight="600", fill="#581C87", bg="#FFFFFF", border="#DDD6FE", mono=True)
    s.line(254, 546, 274, 546, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")
    s.line(60, 546, 116, 546, stroke="#475569", sw=1.8, marker_start="arr_dark", marker_end="arr_dark")
    s.io_pad(104, 546)
    s.text(54, 541, "SPI", size=10, weight="600", fill="#334155", anchor="end")
    s.text(54, 555, "4-Wire", size=9.5, weight="500", fill="#475569", anchor="end")

    # 6. Timer (S2)
    s.rect(118, 600, 134, 84, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=6, shadow=True)
    s.text(185, 623, "Timer", size=12.5, weight="700", fill="#3B0764")
    s.text(185, 641, "32-bit Auto-Reload", size=10, weight="500", fill="#475569")
    s.pill_label(185, 668, "S2: 0x2000_0000", size=9.5, weight="600", fill="#581C87", bg="#FFFFFF", border="#DDD6FE", mono=True)
    s.line(254, 642, 274, 642, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")

    # --- Right Column: 3 Bus Masters (x=394..546, w=152) ---
    # 1. UART Boot Loader (Master 3 - Highest Priority)
    s.rect(394, 110, 152, 102, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=6, shadow=True)
    s.text(470, 135, "UART Boot Loader", size=12.5, weight="700", fill="#3B0764")
    s.text(470, 153, "131B Packet Buffer", size=10, weight="500", fill="#475569")
    s.text(470, 169, "CRC-16 & ROM Writer", size=10, weight="500", fill="#475569")
    s.pill_label(470, 196, "Master 3 (Prio 1)", size=9.5, weight="600", fill="#581C87", bg="#FFFFFF", border="#DDD6FE")
    s.line(344, 162, 392, 162, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")
    s.text(368, 152, "M3", size=9.5, weight="700", fill="#1E293B", mono=True)
    s.line(470, 22, 470, 108, stroke="#475569", sw=1.6, marker_end="arr_dark")
    s.io_pad(470, 46)
    s.text(480, 30, "UART Debug En", size=10, weight="600", fill="#334155", anchor="start")

    # 2. RV32IM Processor Core (Master 0 & Master 1 - FOCUS HIGHLIGHT)
    s.rect(394, 248, 152, 280, fill="url(#grad_focus)", stroke="#D97706", sw=2.2, rx=8, shadow=True)
    s.rect(419, 260, 102, 19, fill="#FEF3C7", stroke="#F59E0B", sw=1.0, rx=9.5)
    s.text(470, 273, "ZOOM-IN CORE", size=9.5, weight="700", fill="#B45309")
    s.text(470, 304, "RV32IM Core", size=15, weight="700", fill="#78350F")
    s.text(470, 323, "3-Stage In-Order CPU", size=10.5, weight="600", fill="#92400E")

    for idx, (lbl, py) in enumerate([("1. Instr Fetch (IF)", 344), ("2. Decode & Regs (ID)", 378), ("3. Execute & Mem (EX)", 412)]):
        s.rect(407, py, 126, 25, fill="#FFFFFF", stroke="#F59E0B", sw=1.1, rx=4, opacity=0.93)
        s.text(470, py + 16.5, lbl, size=10, weight="600", fill="#78350F")
        if idx < 2:
            s.line(470, py + 25, 470, py + 34, stroke="#D97706", sw=1.3)

    s.rect(407, 448, 126, 24, fill="#FEF1E8", stroke="#C2410C", sw=1.0, rx=4)
    s.text(470, 464, "CLINT & Stall Ctrl", size=9.5, weight="600", fill="#9A3412")
    s.text(470, 512, "32-bit Harvard Ports", size=9.5, weight="600", fill="#92400E", italic=True)

    # Core <-> RIB connections
    s.line(344, 302, 392, 302, stroke="#1D4ED8", sw=2.1, marker_start="arr_blue", marker_end="arr_blue")
    s.text(368, 292, "M1: IF", size=9.5, weight="700", fill="#1D4ED8")
    s.line(344, 366, 392, 366, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")
    s.text(368, 356, "M0: Mem", size=9.5, weight="700", fill="#1E293B")
    s.line(342, 428, 392, 428, stroke="#7C3AED", sw=1.5, dash="4,3", marker_end="arr_ctrl")
    s.text(368, 419, "Hold", size=9.5, weight="600", fill="#6D28D9")

    # 3. JTAG Debug (Master 2 - Prio 3)
    s.rect(394, 578, 152, 114, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=6, shadow=True)
    s.text(470, 602, "JTAG Debug", size=12.5, weight="700", fill="#3B0764")
    s.text(470, 620, "TAP / DTM  +  DM", size=10, weight="600", fill="#475569")
    s.text(470, 637, "40-bit DMI Handshake", size=9.5, weight="500", fill="#64748B")
    s.pill_label(470, 675, "Master 2 (Prio 3)", size=9.5, weight="600", fill="#581C87", bg="#FFFFFF", border="#DDD6FE")
    s.line(344, 634, 392, 634, stroke="#1E293B", sw=2.1, marker_start="arr_dark", marker_end="arr_dark")
    # Offset M2 label cleanly to the right of x=359 vertical IRQ track
    s.text(377, 624, "M2", size=9.5, weight="700", fill="#1E293B", mono=True)

    # Timer IRQ -> Core with clean semicircular bridge jump over M2 shaft at (359, 634)
    s.path(
        "M 185 684 L 185 714 Q 185 720 191 720 L 353 720 Q 359 720 359 714 "
        "L 359 640 A 6 6 0 0 1 359 628 L 359 494 Q 359 488 365 488 L 392 488",
        stroke="#7C3AED",
        sw=1.5,
        dash="5,3",
        marker_end="arr_ctrl",
    )
    s.pill_label(268, 723, "Timer IRQ[0]", size=9.5, weight="600", fill="#6D28D9", bg="#F4F7FA")

    # JTAG <-> Core direct channels
    s.line(433, 576, 433, 530, stroke="#0E7490", sw=1.7, marker_start="arr_teal", marker_end="arr_teal")
    s.text(427, 557, "GPR", size=9.5, weight="600", fill="#0E7490", anchor="end")
    s.line(507, 576, 507, 530, stroke="#7C3AED", sw=1.5, dash="4,3", marker_end="arr_ctrl")
    s.text(513, 557, "Halt/Rst", size=9.5, weight="600", fill="#6D28D9", anchor="start")

    # External JTAG pins at bottom SoC boundary
    s.line(436, 766, 436, 694, stroke="#475569", sw=1.7, marker_start="arr_dark", marker_end="arr_dark")
    s.io_pad(436, 744)
    s.text(436, 782, "JTAG (TCK/TMS/TDI/TDO)", size=9.5, weight="600", fill="#334155", anchor="end")
    s.line(510, 692, 510, 766, stroke="#475569", sw=1.6, marker_end="arr_dark")
    s.io_pad(510, 744)
    s.text(510, 782, "Halted", size=9.5, weight="600", fill="#334155", anchor="start")

    # Zoom-in dashed guide lines
    s.line(546, 248, 614, 46, stroke="#D97706", sw=1.6, dash="6,4")
    s.line(546, 528, 614, 744, stroke="#D97706", sw=1.6, dash="6,4")

    # =========================================================================
    # RIGHT PANEL: RV32IM Core Microarchitecture Zoom-In (x=614..1458, y=46..744)
    # =========================================================================
    s.rect(614, 46, 844, 698, fill="#FFFDF7", stroke="#D97706", sw=1.8, rx=10, shadow=True)
    s.text(
        634,
        74,
        "RV32IM Processor Core — 3-Stage Pipeline Microarchitecture",
        size=15.5,
        weight="700",
        fill="#0F172A",
        anchor="start",
    )
    s.rect(1156, 57, 286, 24, fill="#FEF3C7", stroke="#F59E0B", sw=1.1, rx=12)
    s.text(
        1299,
        73,
        "RV32I + M + Zicsr  |  0-Stall Reg Bypass",
        size=10.5,
        weight="700",
        fill="#92400E",
    )

    # --- Three Pipeline Stage Zones (y=132..558) ---
    # Stage 1: FETCH (IF) (x=628..788, w=160)
    s.rect(628, 132, 160, 426, fill="#EFF6FF", stroke="#BFDBFE", sw=1.2, rx=8)
    s.rect(628, 132, 160, 26, fill="#DBEAFE", stroke="none", rx=8)
    s.text(708, 149, "STAGE 1 · FETCH (IF)", size=11, weight="700", fill="#1E3A8A")

    # Stage 2: DECODE (ID) (x=838..1068, w=230)
    s.rect(838, 132, 230, 426, fill="#F0FDF4", stroke="#BBF7D0", sw=1.2, rx=8)
    s.rect(838, 132, 230, 26, fill="#DCFCE7", stroke="none", rx=8)
    s.text(953, 149, "STAGE 2 · DECODE & REGS (ID)", size=11, weight="700", fill="#14532D")

    # Stage 3: EXECUTE / MEM / WB (EX) (x=1118..1444, w=326)
    s.rect(1118, 132, 326, 426, fill="#EFF6FF", stroke="#BFDBFE", sw=1.2, rx=8)
    s.rect(1118, 132, 326, 26, fill="#DBEAFE", stroke="none", rx=8)
    s.text(1281, 149, "STAGE 3 · EXECUTE / MEM / WB (EX)", size=11, weight="700", fill="#1E3A8A")

    # --- Inter-Stage Pipeline Latch Bars ---
    # IF/ID Latch Bar (x=796..830, y=166..540)
    s.rect(796, 166, 34, 374, fill="url(#grad_bus)", stroke="#475569", sw=1.5, rx=5, shadow=True)
    s.path("M 806 166 L 813 176 L 820 166", stroke="#475569", sw=1.3, fill="none")
    s.text(813, 206, "IF", size=11, weight="700", fill="#0F172A")
    s.text(813, 221, "ID", size=11, weight="700", fill="#0F172A")
    s.line(802, 234, 824, 234, stroke="#94A3B8", sw=1.0)
    s.text(813, 278, "PC", size=9.5, weight="600", fill="#334155", mono=True)
    s.text(813, 344, "Inst", size=9.5, weight="600", fill="#334155", mono=True)
    s.text(813, 514, "IRQ", size=9.5, weight="600", fill="#6D28D9", mono=True)

    # ID/EX Latch Bar (x=1076..1110, y=166..540)
    s.rect(1076, 166, 34, 374, fill="url(#grad_bus)", stroke="#475569", sw=1.5, rx=5, shadow=True)
    s.path("M 1086 166 L 1093 176 L 1100 166", stroke="#475569", sw=1.3, fill="none")
    s.text(1093, 206, "ID", size=11, weight="700", fill="#0F172A")
    s.text(1093, 221, "EX", size=11, weight="700", fill="#0F172A")
    s.text(1093, 238, "x13", size=9.5, weight="700", fill="#475569", mono=True)
    s.line(1082, 248, 1104, 248, stroke="#94A3B8", sw=1.0)
    s.text(1093, 282, "rs1/2", size=9.5, weight="600", fill="#334155")
    s.text(1093, 338, "Op1/2", size=9.5, weight="600", fill="#334155")
    s.text(1093, 392, "Jump", size=9.5, weight="600", fill="#334155")
    s.text(1093, 476, "CSR", size=9.5, weight="600", fill="#334155")

    # =========================================================================
    # STAGE 1 DETAILS: PC MUX, +4 Adder, PC Register, RIB M1 Fetch Port
    # (Shifted right slightly inside Stage 1 so left margin x=636..654 gives >=18px straight arrow entry!)
    # =========================================================================
    # Next-PC Trapezoid MUX (x=654..678, y=242..318)
    s.path(
        "M 654 242 L 678 254 L 678 306 L 654 318 Z",
        stroke="#3B6E9C",
        sw=1.5,
        fill="#FFFFFF",
    )
    s.text(666, 284, "MUX", size=9.5, weight="700", fill="#1E3A8A")

    # PC Register (x=694, y=246, w=78, h=68) -> right edge at 772, leaving x=772..786 clean corridor!
    s.rect(694, 246, 78, 68, fill="url(#grad_compute)", stroke="#3B6E9C", sw=1.5, rx=6, shadow=True)
    s.text(733, 273, "PC Reg", size=12.5, weight="700", fill="#0F172A")
    s.text(733, 291, "32-bit", size=10, weight="600", fill="#334155", mono=True)
    s.text(733, 305, "Reset 0x0", size=9.5, weight="500", fill="#475569", mono=True)
    s.line(678, 280, 692, 280, stroke="#1E293B", sw=1.8, marker_end="arr_dark")

    # +4 Adder loop above PC (18px straight entry into MUX!)
    s.op_circle(718, 196, 14, "+4", fill="#FFFFFF", stroke="#3B6E9C", size=11)
    s.path(
        "M 772 266 L 782 266 L 782 196 L 734 196",
        stroke="#1E293B",
        sw=1.5,
        marker_end="arr_dark",
    )
    s.path(
        "M 704 196 L 636 196 L 636 262 L 652 262",
        stroke="#1E293B",
        sw=1.5,
        marker_end="arr_dark",
    )
    # PC -> IF/ID latch (straight 22px segment!)
    s.line(772, 280, 794, 280, stroke="#1E293B", sw=1.7, marker_end="arr_dark")

    # RIB Master 1 Instruction Memory Interface Card (x=648, y=378, w=122, h=84) -> right edge 770!
    s.rect(648, 378, 122, 84, fill="url(#grad_periph)", stroke="#65528F", sw=1.4, rx=6, shadow=True)
    s.text(709, 401, "Instr Fetch Port", size=11.5, weight="700", fill="#3B0764")
    s.text(709, 418, "RIB Master 1 (32b)", size=9.5, weight="600", fill="#475569")
    s.pill_label(709, 445, "Addr -> / <- Inst", size=9.5, weight="600", fill="#1D4ED8", bg="#FFFFFF", border="#BFDBFE")

    # PC -> Instr Fetch Port (Address) & Instr Fetch Port -> IF/ID (Instruction, 18px final horizontal segment!)
    s.line(724, 314, 724, 376, stroke="#1D4ED8", sw=1.8, marker_end="arr_blue")
    s.text(718, 350, "PC[31:0]", size=9.5, weight="600", fill="#1D4ED8", anchor="end", mono=True)
    s.path(
        "M 770 418 L 777 418 L 777 344 L 794 344",
        stroke="#1D4ED8",
        sw=1.9,
        marker_end="arr_blue",
    )

    # External IRQ[7:0] entering IF/ID latch (x=648..762, leaving x=784 completely clear for Hold PC!)
    s.rect(648, 496, 114, 34, fill="#FFFFFF", stroke="#7C3AED", sw=1.2, rx=5, dash="4,2")
    s.text(705, 517, "Async IRQ[7:0]", size=10, weight="600", fill="#6D28D9", mono=True)
    s.line(762, 513, 794, 513, stroke="#7C3AED", sw=1.5, dash="4,3", marker_end="arr_ctrl")

    # =========================================================================
    # STAGE 2 DETAILS: General RegFile (with Bypass), Decoder, CSR File
    # =========================================================================
    # 1. General RegFile (x=852, y=168, w=202, h=116)
    s.rect(852, 168, 202, 116, fill="url(#grad_storage)", stroke="#467A59", sw=1.5, rx=6, shadow=True)
    s.text(953, 191, "General RegFile (32 x 32b)", size=12.5, weight="700", fill="#14532D")
    s.text(953, 208, "2R1W Ports  +  JTAG Debug Port", size=10, weight="500", fill="#334155")
    s.rect(863, 219, 180, 26, fill="#FFFFFF", stroke="#0E7490", sw=1.2, rx=5)
    s.text(953, 236, "EX->ID Write-Through Bypass", size=10, weight="700", fill="#0E7490")
    s.text(953, 270, "x0 Hardwired Zero  |  0-Cycle Read", size=9.5, weight="500", fill="#475569")

    # 2. Instruction Decoder & Immediate Generator (x=852, y=310, w=202, h=104)
    s.rect(852, 310, 202, 104, fill="url(#grad_compute)", stroke="#3B6E9C", sw=1.5, rx=6, shadow=True)
    s.text(953, 335, "Instr Decoder & Imm Gen", size=12.5, weight="700", fill="#0F172A")
    s.text(953, 353, "RV32I / M / Zicsr Opcode Decode", size=10, weight="500", fill="#334155")
    s.text(953, 370, "Operand & Branch Offset Muxing", size=10, weight="500", fill="#475569")
    s.pill_label(953, 396, "Op1/Op2 + Jump Base/Imm", size=9.5, weight="600", fill="#1E3A8A", bg="#FFFFFF", border="#BFDBFE")

    # IF/ID -> Decoder (both arrows have >=16px straight horizontal entry!)
    s.line(830, 344, 850, 344, stroke="#1D4ED8", sw=1.9, marker_end="arr_blue")
    s.path("M 830 280 L 836 280 L 836 368 L 850 368", stroke="#1E293B", sw=1.6, marker_end="arr_dark")

    # Decoder <-> General RegFile
    s.line(908, 310, 908, 286, stroke="#1E293B", sw=1.5, marker_end="arr_dark")
    s.text(902, 302, "rs1/2", size=9.5, weight="600", fill="#334155", anchor="end", mono=True)
    s.line(994, 284, 994, 308, stroke="#0E7490", sw=1.7, marker_end="arr_teal")
    s.text(1000, 302, "rdata", size=9.5, weight="600", fill="#0E7490", anchor="start", mono=True)

    # RegFile & Decoder -> ID/EX latch
    s.line(1054, 266, 1074, 266, stroke="#0E7490", sw=1.7, marker_end="arr_teal")
    s.line(1054, 342, 1074, 342, stroke="#1E293B", sw=1.9, marker_end="arr_dark")
    s.line(1054, 390, 1074, 390, stroke="#1E293B", sw=1.7, marker_end="arr_dark")

    # 3. CSR Register File (x=852, y=438, w=202, h=98 -> bottom at y=536, leaving 22px below for crisp CSR WB arrow!)
    s.rect(852, 438, 202, 98, fill="url(#grad_storage)", stroke="#467A59", sw=1.5, rx=6, shadow=True)
    s.text(953, 460, "CSR Register File", size=12.5, weight="700", fill="#14532D")
    s.text(953, 478, "mstatus, mtvec, mepc, mcause", size=10, weight="600", fill="#334155", mono=True)
    s.text(953, 494, "mie, mscratch, 64-bit cycle", size=10, weight="500", fill="#475569", mono=True)
    s.pill_label(953, 519, "Write-Through CSR Bypass", size=9.5, weight="600", fill="#166534", bg="#FFFFFF", border="#BBF7D0")

    # Decoder <-> CSR File & CSR -> ID/EX
    s.line(916, 414, 916, 436, stroke="#1E293B", sw=1.4, marker_end="arr_dark")
    s.line(988, 438, 988, 416, stroke="#0E7490", sw=1.5, marker_end="arr_teal")
    s.line(1054, 476, 1074, 476, stroke="#0E7490", sw=1.7, marker_end="arr_teal")

    # =========================================================================
    # STAGE 3 DETAILS: Execute & Memory Engine + Multi-Cycle Divider
    # (Shifted right slightly to x=1144..1432 so x=1120..1142 is a clean routing channel!)
    # =========================================================================
    s.rect(1144, 168, 288, 270, fill="#FFFFFF", stroke="#3B6E9C", sw=1.6, rx=7, shadow=True)
    s.text(1268, 189, "Combinational Execute & Memory Unit", size=12, weight="700", fill="#1E3A8A")

    # Sub-unit 1: ALU & Barrel Shifter
    s.rect(1156, 200, 218, 52, fill="url(#grad_compute)", stroke="#3B6E9C", sw=1.2, rx=5)
    s.op_circle(1179, 226, 14, "+/-", fill="#FFFFFF", stroke="#3B6E9C", size=10.5)
    s.text(1282, 221, "ALU & Barrel Shifter", size=11.5, weight="700", fill="#0F172A")
    s.text(1282, 238, "Add/Sub, Logic, SLT, SLL/SRL/SRA", size=9.5, weight="500", fill="#475569")

    # Sub-unit 2: Single-Cycle Multiplier
    s.rect(1156, 258, 218, 50, fill="url(#grad_compute)", stroke="#3B6E9C", sw=1.2, rx=5)
    s.op_circle(1179, 283, 14, "x", fill="#FADBD8", stroke="#B91C1C", text_fill="#991B1B", size=12)
    s.text(1282, 279, "Single-Cycle Multiplier", size=11.5, weight="700", fill="#0F172A")
    s.text(1282, 296, "32x32 -> 64b (MUL / MULH / HSU / HU)", size=9.5, weight="500", fill="#475569")

    # Sub-unit 3: Load / Store Unit (LSU) (placed at row 3 so WB MUX connects cleanly, while Branch sits at row 4 bottom!)
    s.rect(1156, 314, 218, 52, fill="url(#grad_periph)", stroke="#65528F", sw=1.2, rx=5)
    s.text(1265, 335, "Load / Store Unit (LSU)", size=11.5, weight="700", fill="#3B0764")
    s.text(1265, 352, "Byte/Half/Word  <->  RIB M0 (32b)", size=9.5, weight="600", fill="#581C87")

    # Sub-unit 4: Branch & Jump Unit (at row 4 bottom so Redirect output drops straight down cleanly!)
    s.rect(1156, 372, 218, 52, fill="url(#grad_control)", stroke="#A85D34", sw=1.2, rx=5)
    s.op_circle(1179, 398, 14, "=?", fill="#FFFFFF", stroke="#A85D34", size=10.5)
    s.text(1282, 393, "Branch & Jump Unit", size=11.5, weight="700", fill="#7C2D12")
    s.text(1282, 410, "Comparator & Target Adder (JAL/B*)", size=9.5, weight="500", fill="#78350F")

    # Writeback Trapezoid MUX inside right side of EX container (x=1388..1420, y=204..418)
    s.path(
        "M 1388 204 L 1420 222 L 1420 400 L 1388 418 Z",
        stroke="#0E7490",
        sw=1.5,
        fill="#ECFEFF",
    )
    s.text(1404, 307, "WB", size=10, weight="700", fill="#0E7490")
    s.text(1404, 321, "MUX", size=9.5, weight="700", fill="#0E7490")
    for sy in (226, 283, 340, 398):
        s.line(1374, sy, 1386, sy, stroke="#0E7490", sw=1.5, marker_end="arr_teal")

    # ID/EX -> EX Engine feeds (straight 44px arrows!)
    for ey in (226, 283, 340, 398):
        s.line(1110, ey, 1154, ey, stroke="#1E293B", sw=1.7, marker_end="arr_dark")

    # Multi-Cycle Integer Divider (x=1156, y=456, w=276, h=88) -> leaves x=1120..1152 completely clear!
    s.rect(1156, 456, 276, 88, fill="url(#grad_compute)", stroke="#3B6E9C", sw=1.5, rx=6, shadow=True)
    s.op_circle(1186, 500, 17, "div", fill="#FADBD8", stroke="#B91C1C", text_fill="#991B1B", size=10.5)
    s.text(1316, 482, "Multi-Cycle Integer Divider", size=12.5, weight="700", fill="#0F172A")
    s.text(1316, 501, "33-Cycle Trial-Division FSM", size=10, weight="600", fill="#334155")
    s.text(1316, 518, "DIV / DIVU / REM / REMU (32-bit)", size=9.5, weight="500", fill="#475569", mono=True)

    # EX <-> Divider connections
    s.line(1240, 438, 1240, 454, stroke="#1E293B", sw=1.6, marker_end="arr_dark")
    s.line(1404, 456, 1404, 420, stroke="#0E7490", sw=1.7, marker_end="arr_teal")

    # --- Writeback Arcs (EX -> General RegFile & CSR File) ---
    # 1. GPR Writeback along top y=104
    s.path(
        "M 1420 270 L 1434 270 L 1434 110 Q 1434 104 1428 104 L 959 104 Q 953 104 953 110 L 953 166",
        stroke="#0E7490",
        sw=2.2,
        marker_end="arr_teal",
    )
    s.pill_label(
        1188,
        107,
        "GPR Writeback (32b Data + 5b rd) -> Write-Through RegFile",
        size=10,
        weight="700",
        fill="#0E7490",
        bg="#ECFEFF",
        border="#A5F3FC",
    )

    # 2. CSR Writeback from EX to CSR File (clean corridor x=1124, y=554 -> up 16px straight into CSR File y=538!)
    s.path(
        "M 1144 426 L 1126 426 L 1126 554 L 1018 554 L 1018 538",
        stroke="#0E7490",
        sw=1.6,
        marker_end="arr_teal",
    )
    s.pill_label(1072, 556, "CSR WB", size=9.5, weight="600", fill="#0E7490", bg="#FFFDF7")

    # =========================================================================
    # BOTTOM CORRIDOR: Pipeline Control, CLINT, & Hazard Policy Table (y=578..732)
    # =========================================================================
    s.rect(628, 578, 816, 154, fill="#FFF7ED", stroke="#FDBA74", sw=1.3, rx=8)

    # 1. Pipeline Stall & Redirect Controller (x=644, y=592, w=190, h=110 -> bottom at y=702, leaving 24px below!)
    s.rect(644, 592, 190, 110, fill="url(#grad_control)", stroke="#A85D34", sw=1.5, rx=6, shadow=True)
    s.text(739, 616, "Pipeline Stall &", size=12, weight="700", fill="#7C2D12")
    s.text(739, 633, "Redirect Control", size=12, weight="700", fill="#7C2D12")
    s.text(739, 652, "Hold PC  |  Flush IF/ID, ID/EX", size=9.5, weight="600", fill="#78350F")
    s.text(739, 669, "Inputs: Jump, Div Busy,", size=9.5, weight="500", fill="#9A3412")
    s.text(739, 684, "CLINT Trap, RIB Hold, Halt", size=9.5, weight="500", fill="#9A3412")

    # Redirect PC (32b) from Stall/Redirect Ctrl up along left clean track x=636 -> 16px straight into PC MUX (652, 300)!
    s.path(
        "M 658 592 L 658 566 L 636 566 L 636 300 L 652 300",
        stroke="#B45309",
        sw=1.9,
        marker_end="arr_amber",
    )
    s.pill_label(672, 475, "Redirect PC", size=9.5, weight="700", fill="#B45309", bg="#FFFBEB", border="#FDE68A")

    # Hold / Flush (Insert NOP) dashed purple bus:
    # Zero box crossings! Routes up x=784 corridor (between Fetch cards and IF/ID) to PC Reg bottom, plus IF/ID & ID/EX!
    s.line(813, 592, 813, 542, stroke="#7C3AED", sw=1.6, dash="4,3", marker_end="arr_ctrl")
    s.path(
        "M 813 568 L 784 568 L 784 334 L 752 334 L 752 316",
        stroke="#7C3AED",
        sw=1.5,
        dash="4,3",
        marker_end="arr_ctrl",
    )
    s.path(
        "M 813 568 L 1093 568 L 1093 542",
        stroke="#7C3AED",
        sw=1.6,
        dash="4,3",
        marker_end="arr_ctrl",
    )
    s.pill_label(912, 571, "Hold / Flush (NOP)", size=9.5, weight="600", fill="#6D28D9", bg="#FFFDF7")

    # 2. CLINT (Core-Local Interrupt & Trap FSM) (x=854, y=592, w=226, h=110)
    s.rect(854, 592, 226, 110, fill="url(#grad_control)", stroke="#A85D34", sw=1.5, rx=6, shadow=True)
    s.text(967, 616, "CLINT (Trap & IRQ FSM)", size=12.5, weight="700", fill="#7C2D12")
    s.text(967, 635, "Async IRQ & ECALL / EBREAK / MRET", size=9.5, weight="600", fill="#78350F")
    s.text(967, 652, "Multi-Cycle CSR State Update:", size=9.5, weight="500", fill="#9A3412")
    s.text(967, 668, "mepc -> mstatus -> mcause", size=9.5, weight="600", fill="#7C2D12", mono=True)
    s.pill_label(967, 690, "Vector: mtvec / mepc", size=9.5, weight="600", fill="#9A3412", bg="#FFFFFF", border="#FED7AA", mono=True)

    # CSR File <-> CLINT direct vertical channel
    s.line(953, 538, 953, 590, stroke="#A85D34", sw=1.7, marker_start="arr_amber", marker_end="arr_amber")
    # IF/ID IRQ -> CLINT (clean 16px horizontal entry!)
    s.path(
        "M 830 522 L 838 522 L 838 632 L 852 632",
        stroke="#7C3AED",
        sw=1.4,
        dash="4,3",
        marker_end="arr_ctrl",
    )
    # CLINT -> Stall/Redirect Controller (Trap Hold & Vector, 18px straight!)
    s.line(854, 662, 836, 662, stroke="#7C3AED", sw=1.6, dash="4,3", marker_end="arr_ctrl")

    # EX Branch/Jump Target + Divider Busy -> Stall/Redirect Controller via clean corridor x=1138 & bottom y=721 (17px final upward entry!)
    s.path(
        "M 1156 406 L 1138 406 L 1138 721 L 739 721 L 739 704",
        stroke="#B45309",
        sw=1.7,
        marker_end="arr_amber",
    )
    # Divider Busy joins the feedback track to Stall/Redirect Controller with clear directional flow
    s.path(
        "M 1156 500 L 1138 500",
        stroke="#B45309",
        sw=1.6,
        dash="4,3",
    )
    s.pill_label(967, 722, "Branch/Jump Target (32b) & Div Busy Stall", size=9.5, weight="600", fill="#9A3412", bg="#FFF7ED")

    # 3. Companion Micro-Table: Pipeline Hazard & Control Policy (x=1150, y=590, w=282, h=124)
    s.rect(1150, 590, 282, 124, fill="#FFFFFF", stroke="#CBD5E1", sw=1.2, rx=6)
    s.rect(1150, 590, 282, 24, fill="#F1F5F9", stroke="none", rx=6)
    s.text(1291, 606, "Pipeline Hazard & Stall Policy", size=10.5, weight="700", fill="#0F172A")
    s.line(1150, 614, 1432, 614, stroke="#CBD5E1", sw=1.0)

    rows = [
        ("RAW Hazard", "0-Stall Write-Through Bypass"),
        ("Branch / Trap", "EX Redirect + Flush Latches"),
        ("Int Division", "Hold Pipeline (33 Cycles)"),
        ("RIB Contention", "Hold PC (M3 > M0 > M2 > M1)"),
    ]
    for idx, (col1, col2) in enumerate(rows):
        ry = 632 + idx * 21
        if idx > 0:
            s.line(1158, ry - 14, 1424, ry - 14, stroke="#F1F5F9", sw=1.0)
        s.text(1158, ry, col1, size=9.5, weight="700", fill="#334155", anchor="start")
        s.text(1254, ry, col2, size=9.5, weight="500", fill="#475569", anchor="start")

    # =========================================================================
    # BOTTOM LEGEND BAR (x=104..1458, y=800..842)
    # =========================================================================
    s.rect(104, 800, 1354, 42, fill="#F8FAFC", stroke="#CBD5E1", sw=1.1, rx=7)
    s.text(122, 825, "LEGEND:", size=10.5, weight="700", fill="#0F172A", anchor="start")

    legend_boxes = [
        (190, "url(#grad_compute)", "#3B6E9C", "Compute / Decode"),
        (338, "url(#grad_storage)", "#467A59", "Memory / RegFile"),
        (484, "url(#grad_control)", "#A85D34", "Control / Trap FSM"),
        (638, "url(#grad_bus)", "#475569", "Bus Spine / Latch"),
        (786, "url(#grad_periph)", "#65528F", "Peripherals / Debug"),
    ]
    for lx, lfill, lstroke, ltxt in legend_boxes:
        s.rect(lx, 813, 18, 15, fill=lfill, stroke=lstroke, sw=1.2, rx=3)
        s.text(lx + 25, 825, ltxt, size=10, weight="600", fill="#334155", anchor="start")

    s.line(950, 821, 984, 821, stroke="#1E293B", sw=2.1, marker_end="arr_dark")
    s.text(991, 825, "32b Data / Bus", size=10, weight="600", fill="#334155", anchor="start")

    s.line(1092, 821, 1126, 821, stroke="#0E7490", sw=2.1, marker_end="arr_teal")
    s.text(1133, 825, "Writeback / Bypass", size=10, weight="600", fill="#0E7490", anchor="start")

    s.line(1264, 821, 1298, 821, stroke="#7C3AED", sw=1.6, dash="4,3", marker_end="arr_ctrl")
    s.text(1305, 825, "Stall / Flush / IRQ", size=10, weight="600", fill="#6D28D9", anchor="start")

    out_path = Path(__file__).resolve().parent / "architecture.svg"
    out_path.write_text(s.build(), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    generate()
