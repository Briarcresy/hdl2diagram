import unittest
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
PY = sys.executable


def run(*args):
    return subprocess.run(
        [PY, *map(str, args)], capture_output=True, text=True, cwd=ROOT
    )


def svg(name, *flags):
    r = run("scripts/cli.py", "validation", "svg", "--svg", FIX / name, *flags)
    return r.returncode, json.loads(r.stdout)


class CommandCase(unittest.TestCase):
    def check(self, name, cond, detail=""):
        with self.subTest(check=name):
            self.assertTrue(cond, detail or name)
