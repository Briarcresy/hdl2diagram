"""验证实际导出的符号及架构图中的跨组标注。"""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

S = Path(__file__).resolve().parents[1] / "scripts"


sys.path.insert(0, str(S))
from hdl2diagram.visualization.symbols import symbol as make_symbol, load  # noqa: E402


def symbol(name="mux", n=2):
    option = "--inputs" if name == "mux" else "--outputs"
    return subprocess.check_output(
        [
            sys.executable,
            S / "cli.py",
            "visualization",
            "symbols",
            name,
            option,
            str(n),
            "--x",
            "20",
            "--y",
            "10",
            "--scale",
            "2",
            "--id",
            "sel",
        ],
        text=True,
    )


class LibraryTests(unittest.TestCase):
    def test_catalog(self):
        for _, name, *_ in load():
            with self.subTest(name=name):
                result = make_symbol(name)
                self.assertIn('data-source="library"', result.svg)
                self.assertGreater(result.width, 0)
                self.assertGreater(result.height, 0)
                self.assertEqual(set(result.anchors), {"inputs", "outputs", "control"})

    def test_python_and_cli(self):
        mux = make_symbol("mux", x=20, y=10, scale=2, inputs=4, ident="sel")
        self.assertEqual(mux.svg, symbol("mux", 4).strip())
        self.assertEqual((mux.width, mux.height), (128, 160))
        self.assertEqual(
            mux.anchors["inputs"], ((20, 30), (20, 70), (20, 110), (20, 150))
        )
        self.assertEqual(mux.anchors["outputs"], ((148, 90),))
        self.assertEqual(mux.anchors["control"], ((84, 170),))
        self.assertEqual(len(make_symbol("demux", outputs=5).anchors["outputs"]), 5)
        self.assertEqual(len(make_symbol("cmp", compare="multi").anchors["outputs"]), 3)
        self.assertEqual(make_symbol("sync fifo").anchors["control"], ())
        for kwargs in (
            {"scale": 0},
            {"x": float("nan")},
            {"inputs": 2.5},
            {"inputs": True},
            {"ident": "a b"},
        ):
            with self.assertRaises(ValueError):
                make_symbol("mux", **kwargs)


@unittest.skipUnless(shutil.which("inkscape"), "几何检查需要 Inkscape")
class SelectorTests(unittest.TestCase):
    def check_svg(self, fragment, valid):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "test.svg"
            path.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200">'
                '<rect width="240" height="200" fill="white"/>' + fragment + "</svg>"
            )
            r = subprocess.run(
                [
                    sys.executable,
                    S / "cli.py",
                    "validation",
                    "svg",
                    "--svg",
                    path,
                    "--strict",
                    "--bbox-check",
                ],
                capture_output=True,
                text=True,
            )
            report = json.loads(r.stdout)
            self.assertEqual(r.returncode, 0 if valid else 1, report)
            self.assertEqual(report["checks_skipped"], [], report)
            return report

    def test_unknown_library_symbol(self):
        result = self.check_svg(
            symbol().replace(
                'data-library-symbol="MUX"', 'data-library-symbol="Missing"'
            ),
            False,
        )
        self.assertIn("未识别的库图元：Missing", result["warnings"])

    def test_generated(self):
        for kind, n in [("mux", 2), ("mux", 3), ("demux", 4), ("mux", 32)]:
            with self.subTest(kind=kind, n=n):
                self.check_svg(symbol(kind, n), True)

    def test_outside_and_alu(self):
        self.check_svg(
            symbol() + '<text x="99" y="27" font-size="10">A</text>'
            '<rect x="160" y="25" width="66" height="60"/>'
            '<text x="170" y="58">ALU</text>',
            True,
        )

    def test_external_text_inside(self):
        for kind, text in [("mux", "3:1"), ("mux", "A"), ("demux", "Store")]:
            with self.subTest(kind=kind, text=text):
                result = self.check_svg(
                    symbol(kind) + f'<text x="62" y="90">{text}</text>', False
                )
                self.assertIn("内部须留白", str(result["errors"]))

    def test_count(self):
        result = self.check_svg(
            symbol().replace('data-inputs="2"', 'data-inputs="3"'), False
        )
        self.assertIn("实际检测到 2", str(result["errors"]))

    def test_arrow(self):
        marker = '<defs><marker id="tip"><path d="M0 0 L4 2 L0 4 Z"/></marker></defs>'
        for x in (54, 80):
            result = self.check_svg(
                marker + symbol() + f'<path d="M30 50 H{x}" marker-end="url(#tip)"/>',
                x == 54,
            )
            if x == 80:
                self.assertIn("内部有箭头", str(result["errors"]))

    def test_legacy_path(self):
        result = self.check_svg(
            '<path d="M20 20 L100 40 V120 L20 140 Z"/><text x="40" y="90">2:1</text>',
            False,
        )
        self.assertIn("疑似 MUX", str(result["warnings"]))
        self.assertIn("内部须留白", str(result["warnings"]))
