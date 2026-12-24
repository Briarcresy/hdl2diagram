"""只破坏图面而不改 data-*，确认检查器真的看了接线和文字。"""

from pathlib import Path
import shutil
import tempfile
import unittest
from xml.etree import ElementTree as ET

from test_structure import parse
from hdl2diagram.organization.design import build_view
from hdl2diagram.visualization.schematic import render
from hdl2diagram.validation.design import audit, check
from hdl2diagram.validation.svg_check import local, route_points


@unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
class SchematicTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.svg = Path(tmp.name) / "check.svg"
        self.load("duplex")

    def load(self, name):
        self.raw = parse(name)
        self.v = build_view(self.raw)
        self.svg.write_text(render(self.v))
        self.root = ET.parse(self.svg)
        self.ids = {e.get("id"): e for e in self.root.iter() if e.get("id")}

    def bad(self, word):
        ET.register_namespace("", "http://www.w3.org/2000/svg")
        self.root.write(self.svg, encoding="utf-8")
        result = check(self.v, self.svg, False)
        self.assertEqual(result["status"], "failed")
        self.assertIn(word, " ".join(result["errors"]))

    def test_status(self):
        self.assertEqual(audit(self.raw, self.v, self.svg, False)["status"], "partial")
        if shutil.which("inkscape"):
            self.assertEqual(audit(self.raw, self.v, self.svg)["status"], "verified")
        self.v["nodes"].pop()
        with self.assertRaisesRegex(ValueError, "不符"):
            audit(self.raw, self.v, self.svg)

    def test_legend(self):
        entries = {key for key in self.ids if key.startswith("key-")}
        self.assertEqual(len(entries), 16)
        self.ids["legend"].remove(self.ids["key-nc"])
        self.bad("key-nc")

    def test_legend_color(self):
        self.ids["sample-clock"].set("fill", self.ids["sample-reset"].get("fill"))
        self.bad("导线图例颜色")

    def test_timing_colors(self):
        self.load("timing")
        expected = {
            "pulse": "clock",
            "forwarded": "clock",
            "hold_n": "reset",
            "run": "reset",
            "clk_en": "single",
            "reset_done": "single",
            "bus_clk": "bus",
        }
        nets = {w["name"]: w["id"] for w in self.v["nets"]}
        for name, kind in expected.items():
            color = self.ids["sample-" + kind].get("fill")
            paths = [e for e in self.ids["net-" + nets[name]] if local(e.tag) == "path"]
            self.assertTrue(paths, name)
            for path in paths:
                self.assertEqual(path.get("stroke"), color, name)
            for node in self.v["nodes"]:
                for pin in node["pins"]:
                    if pin["net"] == nets[name]:
                        self.assertEqual(self.ids[pin["id"]].get("stroke"), color, name)
        self.ids["route-" + nets["forwarded"] + "-1"].set("stroke", "#b44c24")
        self.bad("导线颜色")

    def test_expression_role(self):
        raw = parse("bindings")
        # 用子模块的复位形参接收 ~en，只应给运算结果标色。
        raw["scopes"]["sink"]["nets"]["sel"]["signal_role"] = "reset"
        view = build_view(raw)
        pins = [pin for node in view["nodes"] for pin in node["pins"]]
        result = [pin.get("signal_role") for pin in pins if pin["label"] == "~en"]
        self.assertEqual(result, ["reset", "reset"])
        self.assertFalse(any(p.get("signal_role") for p in pins if p["label"] == "en"))

    def test_title(self):
        next(e for e in self.ids.values() if e.text == "left").text = "right"
        self.bad("文字不符")

    def test_type(self):
        next(e for e in self.ids.values() if e.text == "channel").text = "not_channel"
        self.bad("文字不符")

    def test_swapped_ports(self):
        node = next(n for n in self.v["nodes"] if n["name"] == "left")
        inputs = [pin["id"] for pin in node["pins"] if pin["dir"] == "in"]
        edges = [el for el in self.root.iter() if el.get("data-to") in inputs]
        self.assertEqual(len(edges), 2)
        # 交换同一模块的两个输入端点，保留方向、元数据和正交折线。
        for el, target in zip(edges, reversed(edges)):
            points = route_points(el)[0]
            y = self.ids[target.get("data-to")].get("cy")
            points[-2:] = [(x, y) for x, _ in points[-2:]]
            el.set("d", "M " + " L ".join(f"{x} {y}" for x, y in points))
        self.bad("落点不符")

    def test_missing_fanout(self):
        for g in self.root.iter():
            paths = [el for el in g if local(el.tag) == "path"]
            if len(paths) > 1:
                g.remove(paths[-1])
                break
        self.bad("连接不完整")

    def test_displaced_junction(self):
        next(e for key, e in self.ids.items() if key.startswith("junction-")).set(
            "cy", "7"
        )
        self.bad("落点不符")

    def test_wrong_network(self):
        self.load("paths")
        next(e for key, e in self.ids.items() if key.startswith("tag-")).text = "W999"
        self.bad("文字不符")

    def test_same_type_swap(self):
        raw = parse("duplex", ["TRACE"])
        v = build_view(raw)
        q1, q2 = [
            p
            for n in v["nodes"]
            if n["kind"] == "instance"
            for p in n["pins"]
            if p["name"] == "q"
        ]
        q1["label"], q2["label"] = q2["label"], q1["label"]
        q1["net"], q2["net"] = q2["net"], q1["net"]
        with self.assertRaisesRegex(ValueError, "left.q"):
            audit(raw, v, self.svg, False)

    def test_missing_pin(self):
        node = next(n for n in self.v["nodes"] if n["name"] == "left")
        node["pins"].pop()
        with self.assertRaisesRegex(ValueError, "left.q"):
            audit(self.raw, self.v, self.svg, False)

    def test_occluded(self):
        label = self.ids["port-p1"]
        x, y = int(label.get("x")), int(label.get("y"))
        ET.SubElement(
            self.ids["drawing"],
            "{http://www.w3.org/2000/svg}rect",
            x=str(x - 20),
            y=str(y - 14),
            width="40",
            height="18",
            fill="white",
        )
        self.bad("遮挡")

    def test_white_wire(self):
        next(e for e in self.root.iter() if local(e.tag) == "path").set(
            "stroke", "#fff"
        )
        self.bad("不可见")

    def test_extra_connection(self):
        ET.SubElement(
            self.ids["drawing"],
            "{http://www.w3.org/2000/svg}line",
            x1="5",
            y1="20",
            x2="130",
            y2="20",
            stroke="blue",
        )
        self.bad("额外直线")

    def test_overlapping_wire(self):
        wire = next(e for e in self.root.iter() if local(e.tag) == "path")
        pts = route_points(wire)[0]
        wire.set("d", "M " + " L ".join(f"{x} {y}" for x, y in pts[:2] + pts))
        self.bad("重叠线段")

    def test_false_header(self):
        self.ids["count"].text = "Instances  1   /   Nets  2"
        self.bad("文字不符")

    def test_hidden_group(self):
        self.ids["group-n1"].set("display", "none")
        self.bad("不可见")

    def test_nc(self):
        next(e for e in self.ids.values() if e.text == "NC").text = "data"
        self.bad("文字不符")


if __name__ == "__main__":
    unittest.main()
