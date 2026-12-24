"""按技能指南在工程目录调用各阶段，检查状态、退出码及用户文件保护。"""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from test_structure import ROOT


@unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
class Commands(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        src = ROOT / "tests/fixtures/structure/duplex.sv"
        self.cli("analysis verilog", "--top", "duplex", src, "-o", "hardware.json")

    def cli(self, name, *args, status=0):
        r = subprocess.run(
            [sys.executable, ROOT / "scripts" / "cli.py", *name.split(), *args],
            cwd=self.work,
            text=True,
            capture_output=True,
        )
        self.assertEqual(r.returncode, status, (r.stdout, r.stderr))
        return r.stdout

    def test_stages(self):
        ir = ["--ir", "hardware.json"]
        self.cli("organization design", *ir, "-o", "view.json")
        view = ["--view", "view.json"]
        self.cli("visualization schematic", *view, "-o", "design.svg")
        # 不允许覆盖已交付的图纸。
        original = (self.work / "design.svg").read_bytes()
        self.cli("visualization schematic", *view, "-o", "design.svg", status=2)
        self.assertEqual((self.work / "design.svg").read_bytes(), original)
        args = [*ir, *view, "--svg", "design.svg"]
        fast = json.loads(
            self.cli("validation design", *args, "--skip-bbox", "--strict", status=1)
        )
        self.assertEqual(fast["status"], "partial")
        self.assertEqual(fast["endpoints"], dict(total=6, bound=5, nc=1, unknown=0))
        if shutil.which("inkscape"):
            self.assertEqual(
                json.loads(self.cli("validation design", *args, "--strict"))["status"],
                "verified",
            )
        path = self.work / "design.svg"
        path.write_text(path.read_text().replace(">left<", ">wrong<", 1))
        self.assertEqual(
            json.loads(self.cli("validation design", *args, "--skip-bbox", status=1))[
                "status"
            ],
            "failed",
        )

    def test_book(self):
        args = ["--ir", "hardware.json", "--recursive", "--skip-bbox"]
        report = json.loads(self.cli("collaboration book", *args, "-o", "book"))
        self.assertEqual(report["scopes"], 3)
        self.assertEqual(
            report, json.loads(self.cli("validation book", *args, "--check", "book"))
        )
        self.assertEqual(
            json.loads(self.cli("collaboration book", *args, "-o", "book", status=1))[
                "status"
            ],
            "failed",
        )
        (self.work / "book" / "index.md").write_text("invalid")
        self.assertEqual(
            json.loads(self.cli("validation book", *args, "--check", "book", status=1))[
                "status"
            ],
            "failed",
        )


if __name__ == "__main__":
    unittest.main()
