"""验证文档导航与通过软链接安装后的命令入口。"""

import json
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
                        self.assertIn(
                            f'id="{anchor}"', target.read_text(encoding="utf-8")
                        )

    def test_skill_version(self):
        def cli(*args):
            return subprocess.check_output(
                [sys.executable, ROOT / "scripts/cli.py", *args],
                cwd=ROOT.parent,
                text=True,
            ).strip()

        version = json.loads(cli("doctor"))["hdl2diagram"]
        self.assertRegex(
            version, r"^(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}(?:-rc\.[1-9]\d*)?$"
        )
        self.assertEqual(cli("--version"), f"hdl2diagram {version}")

    def test_cli_boundaries(self):
        scripts = ROOT / "scripts"
        self.assertEqual([p.name for p in scripts.glob("*.py")], ["cli.py"])
        for command in (
            "unknown",
            "analysis parse",
            "hdl verilog",
            "common guide",
            "collaboration next",
            "visualization export",
            "validation svg",
            "hdl missing",
            "organization book --view x -o y",
            "svg book --ir x -o y",
            "check book --ir x -o y",
        ):
            with self.subTest(command=command):
                result = subprocess.run(
                    [sys.executable, scripts / "cli.py", *command.split()],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_linked_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp) / "hdl2diagram"
            skill.symlink_to(ROOT, target_is_directory=True)
            for name in [
                "hdl parse",
                "hdl query",
                "svg symbols",
                "svg export",
                "check svg",
                "team deliver",
                "doctor",
                "guide",
                "team init",
                "team next",
                "team submit",
            ]:
                with self.subTest(name=name):
                    args = ["alu"] if name == "svg symbols" else ["--help"]
                    result = subprocess.run(
                        [
                            sys.executable,
                            skill / "scripts" / "cli.py",
                            *name.split(),
                            *args,
                        ],
                        cwd=tmp,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(result.returncode, 0, result.stderr)
                    if name == "svg symbols":
                        self.assertIn(">ALU<", result.stdout)
