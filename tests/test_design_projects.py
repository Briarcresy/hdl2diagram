"""用真实项目核对设计图。外部 RTL 不随技能分发，缺少时逐项跳过。"""

from pathlib import Path
import shutil
import tempfile
import unittest

from test_projects import project
from hdl2diagram.collaboration.book import build_book
from hdl2diagram.validation.design import audit
from hdl2diagram.visualization.layout import layout
from hdl2diagram.organization.design import build_view
from hdl2diagram.visualization.schematic import render


class ProjectDrawings(unittest.TestCase):
    def draw(self, raw, scope=None, allowed=()):
        v = build_view(raw, scope)
        with tempfile.TemporaryDirectory() as tmp:
            svg = Path(tmp) / "top.svg"
            svg.write_text(render(v), encoding="utf-8")
            result = audit(raw, v, svg)
        expected = (
            "verified" if shutil.which("inkscape") and not v["issues"] else "partial"
        )
        self.assertFalse(result["errors"])
        self.assertTrue(all(w.startswith(allowed) for w in v["issues"]), v["issues"])
        if shutil.which("inkscape"):
            self.assertEqual(result["warnings"], v["issues"])
        self.assertEqual(result["status"], expected, result)
        return v, result

    def test_uart(self):
        v, r = self.draw(project("uart", "uart"))
        self.assertEqual(
            (r["boundary_ports"], r["instances"], r["endpoints"]["total"]), (15, 2, 18)
        )
        pins = {
            (n["type"], p["name"]): p
            for n in v["nodes"]
            if n["kind"] == "instance"
            for p in n["pins"]
        }
        for name in ("clk", "rst", "prescale"):
            self.assertEqual(pins["uart_tx", name]["net"], pins["uart_rx", name]["net"])
        for side in ("tx", "rx"):
            self.assertEqual(pins["uart_" + side, "busy"]["label"], side + "_busy")

    def test_cpu(self):
        for trace in (False, True):
            with self.subTest(trace=trace):
                raw = project("jyd", "myCPU", ["ENABLE_DEBUG_TRACE"] if trace else [])
                # 切换调试宏会启用过程内的 assign。保留前端弃用提示，不能忽略其他警告。
                allowed = ("%Warning-IEEEMAYDEPRECATE:",) if trace else ()
                v, r = self.draw(raw, allowed=allowed)
                self.assertEqual(r["instances"], 17)
                self.assertEqual(r["boundary_ports"], 14 if trace else 9)
                self.assertEqual(
                    r["endpoints"],
                    dict(
                        total=162,
                        bound=162 if trace else 160,
                        nc=0 if trace else 2,
                        unknown=0,
                    ),
                )
                points = {
                    (n["name"], p["name"])
                    for n in v["nodes"]
                    for p in n["pins"]
                    if p["label"] == "ex_post_result"
                }
                self.assertEqual(
                    points,
                    {
                        ("alu_inst", "Result"),
                        ("ex_mem", "ex_alu_result"),
                        ("npc_inst", "alu_result"),
                    },
                )
                if not trace:
                    drawing = layout(v)
                    direct = {
                        w["name"] for w in v["nets"] if w["id"] in drawing["routes"]
                    }
                    self.assertTrue(
                        {"pc", "pcadd4", "ex_post_result", "wdata"} <= direct
                    )
                    pos = {b.node["name"]: b.col for b in drawing["blocks"].values()}
                    stages = [
                        pos[k]
                        for k in ("pc_inst", "if_id", "id_ex", "ex_mem", "mem_wb")
                    ]
                    self.assertEqual(stages, sorted(set(stages)))

    def test_accelerator(self):
        raw = project("aes128", "Aes128Iterative")
        _, top = self.draw(raw)
        self.assertEqual((top["instances"], top["endpoints"]["bound"]), (1, 8))
        v, inner = self.draw(raw, "Aes128Iterative.u_core")
        self.assertEqual(v["module"], "aes128_iterative_core")
        self.assertEqual(inner["instances"], 4)
        rom = build_view(raw, "Aes128Iterative.u_core.u_sbox_rom.u_rom")
        self.assertIn("Q 的驱动端待核实", rom["issues"])

    def test_fifo(self):
        _, result = self.draw(project("sfifo", "sfifo"))
        self.assertEqual((result["instances"], result["boundary_ports"]), (0, 9))

    def test_interconnect(self):
        raw = project("axi_crossbar", "axi_crossbar")
        _, result = self.draw(raw)
        self.assertEqual(result["instances"], 2)
        pages = build_book(raw, recursive=True)
        scopes = {page["scope"] for page in pages}
        for side in ("rd", "wr"):
            path = f"axi_crossbar.axi_crossbar_{side}_inst"
            self.assertIn(path + ".s_ifaces[0].addr_inst", scopes)
            self.assertIn(path + ".m_ifaces[3].reg_inst", scopes)
            self.assertEqual(
                sum(
                    n["kind"] == "instance"
                    for v in pages
                    if v["scope"] == path
                    for n in v["nodes"]
                ),
                20,
            )


if __name__ == "__main__":
    unittest.main()
