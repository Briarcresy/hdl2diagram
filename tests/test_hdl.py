"""跨平台入口、解析分级与导出回归。"""

import json
from importlib.util import find_spec
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
S = ROOT / "scripts"
sys.path.insert(0, str(S))
from hdl2diagram.validation import svg_check  # noqa: E402
from hdl2diagram.collaboration.delivery import check_languages  # noqa: E402
from hdl2diagram.ir.scope import resolve  # noqa: E402

SAMPLES = {
    "adder.vhd": ("vhdl", "entity Top is port (a: in std_logic); end entity;"),
    "counter.scala": (
        "chisel",
        "import chisel3._\nclass Top extends Module { val io = IO(new Bundle { val a = Input(UInt(8.W)) }) }",
    ),
    "stream.scala": (
        "spinal",
        "import spinal.core._\nclass Top extends Component { val io = new Bundle { val a = in Bool() } }",
    ),
    "am.py": (
        "amaranth",
        "from amaranth import *\nraise RuntimeError('do not execute')\nclass Top(Elaboratable): pass",
    ),
    "my.py": ("myhdl", "from myhdl import block\n@block\ndef Top(a,out): pass"),
    "rule.bsv": ("bsv", "module Top(Empty); endmodule"),
    "module.sv": ("verilog", "module Top(input logic a); endmodule"),
}


class HDL(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name) / "工程 HDL"
        self.folder.mkdir()

    def cmd(self, script, *args, success=True, env=None):
        r = subprocess.run(
            [sys.executable, "-X", "utf8", S / "cli.py", *script.split(), *args],
            cwd=self.folder,
            env=env,
            capture_output=True,
            encoding="utf8",
            timeout=60,
        )
        self.assertEqual(r.returncode == 0, success, r.stdout + r.stderr)
        return r

    def write(self, name, data):
        path = self.folder / name
        path.write_text(data, encoding="utf8")
        return path

    def raw(self, *args):
        self.cmd("analysis parse", *args, "-o", "ir.json")
        return json.loads((self.folder / "ir.json").read_text(encoding="utf8"))

    def test_context_commands(self):
        name = "module.sv"
        self.raw("--backend", "static", self.write(name, SAMPLES[name][1]))
        summary = self.cmd("analysis query", "ir.json", "--summary")
        self.assertEqual(json.loads(summary.stdout)["top"], "Top")
        self.cmd("analysis query", "ir.json", "--trace", "a", success=False)
        guide = self.cmd(
            "common guide", "--role", "architecture", "--topic", "abstraction"
        )
        self.assertIn("abstraction.md#scope", guide.stdout)
        self.assertNotIn("architecture_ir.md", guide.stdout)
        self.assertEqual(guide.stdout.count("【references/"), 1)

    def test_static_languages(self):
        for name, (lang, src) in SAMPLES.items():
            with self.subTest(lang=lang):
                f = self.write(name, src)
                raw = self.raw("--backend", "static", f)
                self.assertEqual(raw["modules"]["Top"]["lang"], lang)
                self.assertFalse(raw["capabilities"]["elaborated"])
                with self.assertRaises(ValueError):
                    resolve(raw, None)
                self.assertIn(
                    "静态",
                    self.cmd(
                        "analysis parse",
                        "--from-ir",
                        "ir.json",
                        "--brief",
                        "--format",
                        "md",
                    ).stdout,
                )
                self.cmd(
                    "analysis parse", "--backend", "static", f, "-o", f, success=False
                )
                self.assertEqual(f.read_text(encoding="utf8"), src)

    def test_snapshot(self):
        f = self.write("top.scala", SAMPLES["counter.scala"][1])
        self.cmd(
            "analysis parse", f, "--snapshot-root", self.folder, "-o", "../raw.json"
        )
        self.assertIn(
            "snapshot",
            json.loads((self.folder.parent / "raw.json").read_text(encoding="utf8")),
        )

    def test_config(self):
        f = self.write("t.sv", SAMPLES["module.sv"][1])
        self.cmd("analysis parse", "--backend", "static", "-DX", f, success=False)
        self.cmd("analysis parse", "--verilator", "missing-tool", f, success=False)

    @unittest.skipUnless(find_spec("pyslang"), "缺少 pyslang")
    def test_slang(self):
        self.write(
            "top.sv",
            """module Cell #(parameter W=1)(input [W-1:0] a); endmodule
module Top(input [1:0] x);
 Cell #(.W(2)) wide(x);
 for(genvar i=0;i<2;i++) begin: lane
   Cell u(x[i]);
 end
endmodule""",
        )
        self.write("top.scala", SAMPLES["counter.scala"][1])
        raw = self.raw("--backend", "pyslang", ".")
        self.assertEqual(raw["analysis_level"], "elaborated")
        self.assertIn("Top", raw["semantic_sources"]["modules"])
        self.assertEqual(raw["modules"]["Top.wide"]["ports"][0]["width_bits"], 2)
        self.assertEqual(raw["modules"]["Top.lane[1].u"]["ports"][0]["width_bits"], 1)
        self.assertTrue(raw["capabilities"]["elaborated"])
        self.assertEqual(resolve(raw, "Top.lane[0].u"), "Top.lane[0].u")
        self.write("broken.sv", "module Bad; Missing u(); endmodule")
        self.cmd("analysis parse", "--backend", "pyslang", "broken.sv", success=False)

    @unittest.skipUnless(find_spec("pyslang"), "缺少 pyslang")
    def test_filelist(self):
        raw = self.raw("--backend", "pyslang", "-f", ROOT / "tests/fixtures/macro.f")
        self.assertEqual(raw["modules"]["macro_top"]["ports"][0]["width_bits"], 4)

    def test_approx(self):
        errors = []
        root = svg_check.safe_root(
            '<svg viewBox="0 0 40 40"><text x="20" y="20">测试</text></svg>'.encode()
        )
        svg_check.approximate(root, (0, 0, 40, 40), errors)
        self.assertTrue(errors)
        for src in (
            b"<svg><script/></svg>",
            b'<svg><image href="http://example.org"/></svg>',
        ):
            with self.assertRaises(ValueError):
                svg_check.safe_root(src)

    @unittest.skipUnless(os.getenv("HDL2DIAGRAM_TEST_BROWSER"), "按需验证真实浏览器")
    def test_browser(self):
        from hdl2diagram.visualization.browser import render_browser
        import struct

        out = self.folder / "结果.png"
        render_browser(ROOT / "tests/fixtures/good.svg", out, 96, 400)
        self.assertEqual(struct.unpack(">II", out.read_bytes()[16:24]), (400, 300))

    def test_chinese_labels(self):
        for i, markup in enumerate(
            (
                "<text>FIFO。</text>",
                "<defs><text>取指</text></defs>",
                '<g display="none"><text>取指</text></g>',
                '<text>PC<tspan style="visibility:hidden">取指</tspan></text>',
            )
        ):
            path = self.write(f"hidden{i}.svg", f"<svg>{markup}</svg>")
            with self.assertRaisesRegex(ValueError, "中文"):
                check_languages({"zh": path})
        check_languages(
            {
                "zh": self.write(
                    "valid.svg", "<svg><text><tspan>取指</tspan></text></svg>"
                )
            }
        )

    def test_bilingual_guard(self):
        svg = (ROOT / "tests/fixtures/good.svg").read_text(encoding="utf8")
        for lang in ("zh", "en"):
            self.write("T." + lang + ".svg", svg)
        self.cmd("collaboration deliver", "T", success=False)
        self.assertFalse(list(self.folder.glob("*.png")))

    @unittest.skipUnless(
        os.getenv("HDL2DIAGRAM_TEST_BROWSER") and find_spec("pyslang"), "需要完整环境"
    )
    def test_windows_flow(self):
        src = self.write(
            "顶层 设计.sv", "module Top(input a, output b); assign b=a; endmodule"
        )
        self.write("source.f", f'"{src}"')
        self.raw("--backend", "pyslang", "-f", "source.f")
        svg = (ROOT / "tests/fixtures/good.svg").read_text(encoding="utf8")
        self.write(
            "Top.zh.svg", svg.replace("Fetch", "取指").replace("Execute", "执行")
        )
        self.write("Top.en.svg", svg)
        self.cmd("collaboration deliver", "Top")
        for lang in ("zh", "en"):
            self.assertTrue((self.folder / f"Top.{lang}.png").is_file())
