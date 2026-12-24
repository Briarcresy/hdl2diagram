"""验证实际导出的符号及展示图中的跨组标注。"""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

S = Path(__file__).resolve().parents[1] / "scripts"


def symbol(name="mux", n=2):
    option = "--inputs" if name == "mux" else "--outputs"
    return subprocess.check_output(
        [
            sys.executable,
            S / "cli.py", "visualization", "symbols",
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
                    S / "cli.py", "validation", "svg",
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
