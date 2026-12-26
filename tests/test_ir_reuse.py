"""从已有硬件事实提取摘要，不重复执行 Verilator。"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from test_structure import ROOT, parse
from hdl2diagram.ir.hardware import brief


@unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
class ReuseTests(unittest.TestCase):
    def test_reuse(self):
        raw = parse("duplex")
        with tempfile.TemporaryDirectory() as work:
            f = Path(work) / "rtl.json"
            f.write_text(json.dumps(raw))

            def run(*args):
                return subprocess.run(
                    [
                        sys.executable,
                        ROOT / "scripts/cli.py",
                        "analysis",
                        "verilog",
                        "--from-ir",
                        f,
                        "--brief",
                        "--verilator",
                        "/no-such-verilator",
                        *args,
                    ],
                    capture_output=True,
                    text=True,
                )

            result = run()
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), brief(raw))
            self.assertIn("channel ×2", run("--format", "md").stdout)
            self.assertNotEqual(run("--top", "duplex").returncode, 0)
            self.assertNotEqual(run("-o", f).returncode, 0)
            self.assertEqual(json.loads(f.read_text()), raw)


if __name__ == "__main__":
    unittest.main()
