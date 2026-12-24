"""独立核对源代码，不能用生成的边列表反向构造预期结果。"""

import shutil
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from hdl2diagram.analysis.verilator import build_ir_raw  # noqa: E402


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

    def test_enum_struct_and_arrays(self):
        raw = parse("types")
        mod = raw["modules"]["types"]
        scope = raw["scopes"]["types"]
        ports = {p["name"]: p for p in mod["ports"]}
        self.assertEqual(ports["flags"]["width_bits"], 8)
        self.assertEqual(ports["state"]["width_bits"], 2)
        self.assertEqual(ports["data"]["range"], "[3:0][7:0]")
        for item in (
            ports["rows"],
            scope["nets"]["rows"],
            mod["instances"][0]["pins"][0],
        ):
            self.assertIsNone(item["width_bits"])
            self.assertEqual(item["element_bits"], 8)
            self.assertEqual(item["element_range"], "7:0")
            self.assertEqual(item["unpacked_dims"], ["[2:3]", "[1:0]"])
            self.assertEqual(item["range"], "7:0 unpacked [2:3][1:0]")
        a = {x["lhs"]: x for x in scope["assigns"]}
        self.assertEqual(a["result"]["kind"], "expr")
        self.assertIn("bits(data)[", a["result"]["raw_expr"])
        self.assertIn("+: 8]", a["result"]["raw_expr"])
        self.assertIn("status", a["status"]["write_targets"])

    def test_interface_members(self):
        raw = parse("ifields")
        instances = raw["modules"]["ifields"]["instances"]
        gate = next(i for i in instances if i["instance_name"] == "a")
        self.assertEqual(
            [p["raw_expr"] for p in gate["pins"]],
            ["link[0].valid", "link[1].ready", "active"],
        )
        scope = raw["scopes"]["ifields"]
        self.assertFalse(scope["unresolved_refs"])
        self.assertEqual(scope["nets"]["link[0].data"]["width_bits"], 8)
        assigns = {a["lhs"]: a for a in scope["assigns"]}
        self.assertEqual(assigns["extra"]["rhs_refs"], ["link[0].data"])
        self.assertEqual(assigns["link[0].ready"]["kind"], "const")
        self.assertEqual(
            {a["lhs"] for a in raw["scopes"]["sender"]["assigns"]},
            {"req.data", "req.valid"},
        )

    def test_hierarchical_references(self):
        scope = parse("xrefs")["scopes"]["xrefs"]
        self.assertEqual(scope["unresolved_refs"], {"u.hidden": "xrefs.sv:14"})
        assigns = {a["lhs"]: a for a in scope["assigns"]}
        self.assertEqual(assigns["y"]["rhs_refs"], ["lane[1].tmp"])
        self.assertEqual(assigns["seen"]["kind"], "unknown")
        self.assertIn("u.hidden", assigns["seen"]["raw_expr"])
        self.assertFalse(assigns["seen"]["rhs_refs"])

    def test_count_and_stream(self):
        records = parse("stream_bits")["scopes"]["stream_bits"]["assigns"]
        expr = {a["lhs"]: a for a in records}
        self.assertIn("$countones(data_in)", expr["count"]["raw_expr"])
        self.assertEqual(expr["reversed"]["raw_expr"], "{<<{data_in}}")
        self.assertEqual(expr["swapped"]["raw_expr"], "{<<4{data_in}}")
        for lhs in ("reversed", "swapped", "count"):
            self.assertEqual(expr[lhs]["kind"], "expr")
            self.assertEqual(expr[lhs]["rhs_refs"], ["data_in"])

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
