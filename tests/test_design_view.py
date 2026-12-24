"""设计视图的对象来自独立核对的 RTL 声明，不使用旧的点对点边作为预期。"""

from pathlib import Path
import shutil
import tempfile
import unittest
from test_structure import ROOT, parse
from hdl2diagram.analysis.verilator import build_ir_raw
from hdl2diagram.organization.design import (
    build_view,
    create_file,
    parameter_value,
    selection,
    split_drivers,
)
from hdl2diagram.visualization.layout import port_text


def lookup(view):
    return {
        (node["name"], pin["name"]): pin
        for node in view["nodes"]
        if node["kind"] == "instance"
        for pin in node["pins"]
    }


class InputTests(unittest.TestCase):
    def test_split_drivers(self):
        meta = dict(width_bits=32, range="[0:3][7:0]")
        self.assertEqual(selection("a", meta, "a[0]"), ((), 24, 31))
        self.assertEqual(selection("a", meta, "a[3][5:3]"), ((), 3, 5))
        self.assertIsNone(selection("a", meta, "a[4]"))

        def group(*targets):
            pins = [dict(label=t, kind="slice") for t in targets]
            return split_drivers("a", meta, pins)

        self.assertTrue(group("a[3], bits(a)[3:0]", "a[2]", "a[0:1]"))
        self.assertFalse(group("a[3]", "bits(a)[8:7]"))
        self.assertFalse(group("a[2]", "a[2][5]"))
        self.assertFalse(group("a[2]", "a[i]"))

    def test_literal(self):
        self.assertEqual(parameter_value("64'h726f6d2e64617461"), '"rom.data"')
        for value in (
            "64'h006f6d2e64617461",
            "64'h726f6d2e645c7461",
            "72'h726f6d2e64617461",
        ):
            self.assertEqual(parameter_value(value), value)

    def test_refuse_brief(self):
        with self.assertRaisesRegex(ValueError, "完整 IR"):
            build_view({"top_module": "top", "modules": {}})

    def test_keep_user_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.sv"
            path.write_text("module a; endmodule")
            with self.assertRaises(FileExistsError):
                create_file(path, "bad")
            self.assertEqual(path.read_text(), "module a; endmodule")


@unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
class Views(unittest.TestCase):
    def test_generated_instances(self):
        raw = parse("paths")
        v = build_view(raw)
        self.assertFalse(v["issues"])
        p = lookup(v)
        self.assertNotEqual(p["lane[0].src", "q"]["net"], p["lane[1].src", "q"]["net"])
        self.assertEqual(
            p["lane[0].src", "q"]["net"], p["lane[0].first.dst", "d"]["net"]
        )
        self.assertEqual(p["lane[1].src", "d"]["label"], "a[3:2]")
        self.assertEqual(
            build_view(raw, "paths.lane[1].other.dst")["params"], ["W = 2"]
        )
        self.assertEqual(build_view(raw, "paths.u")["params"], ["W = 4"])
        with self.assertRaisesRegex(ValueError, "实例路径"):
            build_view(raw, "paths.tap")

    def test_config_and_unknown(self):
        raw = parse("duplex")
        v = build_view(raw)
        self.assertEqual(lookup(v)["right", "q"]["kind"], "nc")
        self.assertFalse(v["issues"])
        v = build_view(parse("duplex", ["TRACE"]))
        self.assertEqual(lookup(v)["right", "q"]["label"], "b")
        # 模拟前端未返回绑定。不能擅自记为 NC。
        raw["modules"]["duplex"]["instances"][1]["pins"].pop()
        v = build_view(raw)
        self.assertEqual(lookup(v)["right", "q"]["kind"], "unknown")
        self.assertTrue(v["issues"])

    def test_elements(self):
        v = build_view(parse("types"))
        self.assertFalse(v["issues"])
        self.assertEqual(
            port_text(lookup(v)["port_a", "rows"]), "rows [2:3][1:0] × [7:0]"
        )
        raw = parse("lane_store")
        v = build_view(raw)
        self.assertFalse(v["issues"])
        outputs = {
            p["label"]: p["width"]
            for n in v["nodes"]
            if n["kind"] == "logic"
            for p in n["pins"]
            if p["dir"] == "out"
        }
        self.assertEqual(outputs, {"mem[0]": 8, "mem[1]": 8, "q[7:0]": 8, "q[15:8]": 8})
        seq = [a for a in raw["scopes"]["lane_store"]["assigns"] if a["kind"] == "seq"]
        seq[1]["write_targets"] = seq[0]["write_targets"]
        self.assertIn("mem 有多个驱动端", str(build_view(raw)["issues"]))

    def test_operands(self):
        v = build_view(parse("bindings"))
        pins = lookup(v)
        self.assertFalse(v["issues"])
        self.assertEqual(pins["u", "d"]["label"], "(a + b)")
        self.assertEqual(pins["u", "sel"]["label"], "~en")
        self.assertEqual(pins["partial", "sel"]["kind"], "slice")
        self.assertEqual(pins["slices", "sel"]["kind"], "const")
        gate = next(n for n in v["nodes"] if n["name"] == "u.d")
        self.assertEqual(
            {p["label"] for p in gate["pins"] if p["dir"] == "in"}, {"a", "b"}
        )
        self.assertNotIn(
            pins["u", "d"]["net"], {p["net"] for p in gate["pins"] if p["dir"] == "in"}
        )

    def test_interface_assignments(self):
        raw = parse("ifields")
        for scope in ("ifields", "ifields.r", "ifields.s"):
            self.assertFalse(build_view(raw, scope)["issues"])
        pins = lookup(build_view(raw))
        self.assertEqual(pins["a", "b"]["net"], pins["r", "link.ready"]["net"])
        self.assertNotEqual(pins["a", "a"]["net"], pins["s", "req.valid"]["net"])

    def test_unknown_path(self):
        v = build_view(parse("xrefs"))
        self.assertIn("u.hidden", str(v["issues"]))
        raw = parse("duplex")
        raw["modules"][raw["modules"]["duplex"]["instances"][0]["module_type"]][
            "parameters"
        ][0]["value"] = None
        self.assertIn("参数值待核实", str(build_view(raw)["issues"]))

    def test_interface(self):
        raw = build_ir_raw([str(ROOT / "tests/fixtures/interfaces.sv")])
        v = build_view(raw)
        p = lookup(v)
        self.assertEqual(p["s", "out[1].req"]["dir"], "out")
        self.assertEqual(p["d", "inp.req"]["dir"], "in")
        self.assertEqual(p["s", "out[1].req"]["net"], p["d", "inp.req"]["net"])
        self.assertNotEqual(p["s", "out[0].req"]["net"], p["d", "inp.req"]["net"])
        self.assertEqual(p["monitor", "plain"]["dir"], "?")
        self.assertIn("?", port_text(p["monitor", "plain"]))
        self.assertTrue(v["issues"])


if __name__ == "__main__":
    unittest.main()
