"""时钟复位的名称边界、过程证据与层次传递。"""

import shutil
import unittest
from test_structure import parse
from hdl2diagram.ir.hardware import brief
from hdl2diagram.ir.timing import name_role, annotate_timing


class TimingTests(unittest.TestCase):
    def test_names(self):
        for name in (
            "clk",
            "CLK_100MHz",
            "aClk",
            "cpuClock",
            "i_clk",
            "S_AXI_ACLK",
            "pclk",
            "clk_i",
            "bus.sys_clk_o",
        ):
            self.assertEqual(name_role(name), "clock", name)
        for name in (
            "rst",
            "rst_ni",
            "reset_n_i",
            "rstn",
            "nRESET",
            "por_n",
            "coreResetN",
            "S_AXI_ARESETN",
            "PRESETn",
        ):
            self.assertEqual(name_role(name), "reset", name)
        for name in (
            "first",
            "burst",
            "clk_en",
            "rst_count",
            "reset_done",
            "clock_enable",
            "clk_div_sel",
            "my_reset_req",
            "preset",
            "data",
        ):
            self.assertIsNone(name_role(name), name)

    def test_conflicting_evidence(self):
        nets = {"clk": {"width_bits": 1}}
        assignments = [
            dict(kind="seq", event_roles={"clk": role}) for role in ("clock", "reset")
        ]
        annotate_timing({"m": dict(nets=nets, assigns=assignments, instances=[])})
        self.assertEqual(nets["clk"]["signal_role"], "single")

    @unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
    def test_roles(self):
        raw = parse("timing")
        nets = raw["scopes"]["timing"]["nets"]
        for name in ("pulse", "forwarded"):
            self.assertEqual(nets[name]["signal_role"], "clock")
        for name in ("hold_n", "run"):
            self.assertEqual(nets[name]["signal_role"], "reset")
        for name in ("clk_en", "reset_done", "bus_clk"):
            self.assertNotIn("signal_role", nets[name])
        hints = str(brief(raw)["hints"])
        self.assertIn("pulse", hints)
        self.assertNotIn("bus_clk", hints)
        self.assertEqual(
            raw["scopes"]["stage_clock"]["assigns"][0]["event_roles"],
            {"clear_b": "reset", "tick": "clock"},
        )
