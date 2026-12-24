import unittest
import shutil
import tempfile
import struct
from pathlib import Path

from cli_helpers import CommandCase, run, FIX


class Commands(CommandCase):
    @unittest.skipUnless(
        shutil.which("inkscape") or shutil.which("rsvg-convert"), "缺少所需外部工具"
    )
    def test_crop(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory) / "image.svg"
            dest = tmp.with_suffix(".png")
            dest.write_bytes(b"original")

            def export(*args):
                return run(
                    "scripts/cli.py", "visualization", "export",
                    "--svg",
                    FIX / "good.svg",
                    "-o",
                    dest,
                    "--width",
                    "1000",
                    *args,
                )

            r = export("--crop", "0,0,10000,10000")
            self.check(
                "裁剪失败保留原图",
                r.returncode != 0 and dest.read_bytes() == b"original",
                r.stderr,
            )
            r = export()
            self.check(
                "栏宽预览",
                r.returncode == 0
                and struct.unpack(">II", dest.read_bytes()[16:24]) == (1000, 750),
                r.stderr,
            )
