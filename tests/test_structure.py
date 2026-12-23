"""独立核对源代码，不能用生成的边列表反向构造预期结果。"""

import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from parse_verilog import build_ir_raw  # noqa: E402


def parse(name, defines=()):
    src = ROOT / "tests" / "fixtures" / "structure" / (name + ".sv")
    return build_ir_raw([str(src)], name, defines=defines)


@unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
class StructureTest(unittest.TestCase):
    def test_pin_inventory(self):
        for trace in (False, True):
            raw = parse("duplex", ["TRACE"] if trace else [])
            mod = raw["modules"]["duplex"]
            self.assertEqual(len(mod["ports"]), 4 if trace else 3)
            actual = {
                (i["instance_name"], p["port"]): p["raw_expr"]
                for i in mod["instances"]
                for p in i["pins"]
            }
            self.assertEqual(
                actual,
                {
                    ("left", "clk"): "clk",
                    ("left", "d"): "data",
                    ("left", "q"): "a",
                    ("right", "clk"): "clk",
                    ("right", "d"): "data",
                    ("right", "q"): "b" if trace else "",
                },
            )

    def test_declared_indices(self):
        scope = parse("ranges")["scopes"]["ranges"]
        expr = {a["lhs"]: a["raw_expr"] for a in scope["assigns"]}
        self.assertEqual(expr["u"], "a[6:5]")
        self.assertEqual(expr["v"], "b[2:3]")
        self.assertEqual(expr["ph"], "p[2]")
        self.assertEqual(expr["x"], "m[3]")
        self.assertEqual(expr["w"], "bits(p)[10]")

    def test_generated_paths(self):
        raw = parse("paths")
        inst = raw["modules"]["paths"]["instances"]
        self.assertEqual(
            [i["instance_name"] for i in inst],
            [
                "lane[0].src",
                "lane[0].first.dst",
                "lane[1].src",
                "lane[1].other.dst",
                "u",
            ],
        )
        self.assertEqual({i["orig_module_type"] for i in inst}, {"tap"})
        self.assertEqual([i["pins"][0]["width_bits"] for i in inst], [2, 2, 2, 2, 4])
        self.assertEqual(inst[0]["source"], "paths.sv:8")
        self.assertNotEqual(inst[0]["module_type"], inst[-1]["module_type"])
        self.assertEqual(
            raw["modules"][inst[0]["module_type"]]["parameters"][0]["name"], "W"
        )
        for j in (0, 1):
            wire = f"lane[{j}].link"
            self.assertEqual(inst[2 * j]["pins"][1]["refs"], [wire])
            self.assertEqual(inst[2 * j + 1]["pins"][0]["refs"], [wire])

    def test_operators_not_wires(self):
        raw = parse("bindings")
        pins = {
            i["instance_name"]: {p["port"]: p for p in i["pins"]}
            for i in raw["modules"]["bindings"]["instances"]
        }
        self.assertIn("+", pins["u"]["d"]["raw_expr"])
        self.assertIn("~", pins["u"]["sel"]["raw_expr"])
        self.assertEqual(pins["u"]["sel"]["kind"], "expr")
        self.assertEqual(pins["slices"]["d"]["raw_expr"], "{a[7:4], b[3:0]}")
        self.assertEqual(pins["partial"]["sel"]["raw_expr"], "a[2]")
        self.assertEqual(pins["slices"]["sel"]["kind"], "const")
        for inst in ("slices", "partial"):
            self.assertEqual(pins[inst]["q"]["kind"], "unconnected")
        scope = raw["scopes"]["bindings"]
        for edge in scope["edges"]:
            self.assertNotIn(edge["net"], ("sum", "a", "en"))
        assigns = {a["lhs"]: a for a in scope["assigns"]}
        self.assertEqual(assigns["mirror"]["kind"], "alias")
        self.assertEqual(assigns["sum"]["kind"], "expr")
        self.assertEqual(assigns["mix"]["kind"], "comb")
        self.assertEqual(assigns["stage"]["kind"], "seq")
        self.assertEqual(assigns["z"]["kind"], "const")


if __name__ == "__main__":
    unittest.main()
