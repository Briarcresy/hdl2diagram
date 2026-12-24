"""检验确定性、布局可调整性以及生成 SVG 的独立几何校样。"""

from pathlib import Path
import shutil
from types import SimpleNamespace
import tempfile
import unittest
import xml.etree.ElementTree as ET

from test_structure import parse
from hdl2diagram.organization.design import build_view
from hdl2diagram.visualization.layout import layout
from hdl2diagram.visualization.schematic import render
from hdl2diagram.validation.svg_check import inspect, local, route_points


@unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
class Render(unittest.TestCase):
    def test_labels_and_routes(self):
        v = build_view(parse("duplex"))
        self.assertEqual(render(v), render(v))
        root = ET.fromstring(render(v))
        paths = [el for el in root.iter() if local(el.tag) == "path"]
        self.assertGreater(len(paths), 3)
        for el in paths:
            points = route_points(el)[0]
            self.assertTrue(
                all(x == u or y == w for (x, y), (u, w) in zip(points, points[1:]))
            )
        self.assertTrue(
            any(el.get("id", "").startswith("junction-") for el in root.iter())
        )
        self.assertIn("NC", list(root.find(".//*[@id='drawing']").itertext()))
        self.assertEqual(
            [el.text for el in root.iter() if el.text == "channel"], ["channel"] * 2
        )

    def test_stages_and_source(self):
        v = build_view(parse("stages"))
        nodes = {n["name"]: n for n in v["nodes"] if n["kind"] == "instance"}
        for order, fixed in [
            (["first", "second", "last"], []),
            (["last", "first", "second"], [["last"], ["first"], ["second"]]),
        ]:
            blocks = layout(v, fixed)["blocks"]
            positions = [blocks[nodes[key]["id"]].x for key in order]
            self.assertTrue(positions[0] < positions[1] < positions[2])
        svg = ET.fromstring(render(v))
        for n in nodes.values():
            self.assertEqual(svg.find(f".//*[@id='src-{n['id']}']").text, n["source"])

    def test_user_layout(self):
        v = build_view(parse("duplex"))
        root = ET.fromstring(render(v, [["right"], ["left"]]))
        xs = {
            node["name"]: int(root.find(f".//*[@id='{node['id']}']").get("x"))
            for node in v["nodes"]
        }
        self.assertLess(xs["right"], xs["left"])
        for bad in ([["left", "left"]], [["channel"]], ["right"]):
            with self.assertRaises(ValueError):
                render(v, bad)

    @unittest.skipUnless(shutil.which("inkscape"), "缺少 Inkscape")
    def test_geometry(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("paths", "bindings", "duplex", "lane_store", "types"):
                with self.subTest(name=name):
                    path = Path(tmp) / "test.svg"
                    path.write_text(render(build_view(parse(name))))
                    errors, warnings, info = [], [], []
                    args = SimpleNamespace(
                        svg=path,
                        design=True,
                        english_only=False,
                        warn_instance_names=False,
                        bbox_check=True,
                    )
                    inspect(args, errors, warnings, info)
                    self.assertFalse(errors + warnings + info, errors + warnings + info)


if __name__ == "__main__":
    unittest.main()
