"""验证文件扫描、图元加载、校验和双语导出的复用边界。"""

from contextlib import redirect_stdout
import io
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from hdl2diagram.collaboration import delivery  # noqa: E402
from hdl2diagram.hdl import frontend, inputs  # noqa: E402
from hdl2diagram.svg import symbols  # noqa: E402
from hdl2diagram.validation import svg_check  # noqa: E402


class SharedPaths(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()

    def test_catalog_read_once(self):
        symbols._catalog.cache_clear()
        with patch.object(ET, "parse", wraps=ET.parse) as parse:
            symbols.symbol("mux", inputs=4)
            self.assertEqual(len(symbols.symbol("mux").anchors["inputs"]), 2)
            symbols.symbol("alu")
            for variant in [*symbols.RELATIONS, "multi", "selectable"]:
                symbols.symbol("cmp", compare=variant)
            files = list(symbols.LIBRARY.glob("*.svg"))
            self.assertCountEqual([c.args[0] for c in parse.call_args_list], files)
        with self.assertRaisesRegex(ValueError, "SVG"):
            symbols.load(self.root / "legacy.md")

    @unittest.skipUnless(shutil.which("verilator"), "需要 Verilator")
    def test_single_scan_and_compilation_order(self):
        inc = self.root / "include"
        inc.mkdir()
        (inc / "width.svh").write_text("`define W 4\n")
        pkg = self.root / "z_pkg.sv"
        pkg.write_text("package cfg; parameter W=4; endpackage\n")
        top = self.root / "a.sv"
        top.write_text(
            '`include "width.svh"\nmodule Top(input logic [cfg::W-1:0] a, output logic [`W-1:0] b); assign b=a; endmodule\n'
        )
        args = SimpleNamespace(
            inputs=[self.root],
            snapshot_root=None,
            incdir=[],
            define=[],
            top="Top",
            backend="verilator",
            verilator="verilator",
        )
        with patch.object(Path, "rglob", autospec=True, side_effect=Path.rglob) as scan:
            raw = frontend.analyze(args)
            scan.assert_called_once_with(self.root, "*")
        self.assertEqual(raw["source_files"], [pkg.name, top.name])
        self.assertEqual(inputs.collect([top, pkg, top]).ordered_sv(), [top, pkg])

    def test_single_tree_and_original_ids(self):
        svg = self.root / "sample.svg"
        svg.write_text(
            (ROOT / "tests/fixtures/good.svg")
            .read_text()
            .replace("Fetch", "取指")
            .replace('x="40"', 'id="unit" x="40"'),
            encoding="utf8",
        )
        view = {"blocks": [{"id": "unit"}], "links": []}
        with (
            patch.object(ET, "parse", side_effect=AssertionError("重复读取")),
            patch.object(ET, "fromstring", wraps=ET.fromstring) as parse,
        ):
            result = svg_check.validate_svg(svg, language="zh", view=view)
            self.assertTrue(result["ok"], result)
            self.assertEqual(parse.call_count, 1)
        view["blocks"][0]["id"] = "bbox4"
        with patch.object(svg_check, "geometry") as geometry:
            result = svg_check.validate_svg(svg, view=view, bbox_check=True)
            self.assertIn("bbox4", result["errors"][0])
            geometry.assert_not_called()

    def test_failed_second_render_keeps_both_outputs_unpublished(self):
        svg = (ROOT / "tests/fixtures/good.svg").read_text()
        (self.root / "Top.zh.svg").write_text(
            svg.replace("Fetch", "取指"), encoding="utf8"
        )
        (self.root / "Top.en.svg").write_text(svg)

        def render(source, dest, dpi):
            if source.name == "Top.en.svg":
                raise ValueError("第二次渲染失败")
            dest.write_bytes(b"staged")

        with (
            redirect_stdout(io.StringIO()),
            patch.object(svg_check, "geometry"),
            patch.object(delivery, "render", side_effect=render) as renderer,
            patch("subprocess.run", side_effect=AssertionError("不应重启 CLI")),
        ):
            with self.assertRaisesRegex(ValueError, "第二次"):
                delivery.deliver(SimpleNamespace(base=self.root / "Top", strict=True))
            self.assertEqual(renderer.call_count, 2)
        self.assertFalse(list(self.root.rglob("*.png")))
