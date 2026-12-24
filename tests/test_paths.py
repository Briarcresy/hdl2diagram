"""验证文档导航与通过软链接安装后的命令入口。"""

from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PathTests(unittest.TestCase):
    def test_local_links(self):
        files = list(ROOT.glob("*.md"))
        for folder in ("references", "evals"):
            files.extend((ROOT / folder).rglob("*.md"))
        for page in files:
            body = page.read_text(encoding="utf-8")
            for link in re.findall(r"\]\(([^)]+)\)", body):
                if "://" in link:
                    continue
                with self.subTest(page=page.name, link=link):
                    path, _, anchor = link.partition("#")
                    target = page.parent / path if path else page
                    self.assertTrue(target.is_file())
                    if anchor:
                        self.assertIn(f'id="{anchor}"', target.read_text(encoding="utf-8"))

    def test_linked_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "hdl2diagram"
            skill.symlink_to(ROOT, target_is_directory=True)
            for name in ("read_guide", "query_ir", "doctor", "deliver", "parse_hdl", "parse_verilog", "design_view", "render_design", "design_book",
                         "design_check", "collaborate", "symbols", "svg_check", "export_png"):
                with self.subTest(name=name):
                    args = ["alu"] if name == "symbols" else ["--help"]
                    result = subprocess.run(
                        [sys.executable, skill / "scripts" / (name + ".py"), *args],
                        cwd=tmp, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    if name == "symbols":
                        self.assertIn(">ALU<", result.stdout)
