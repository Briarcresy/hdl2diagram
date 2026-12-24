import json
import os
import tempfile
from pathlib import Path
import subprocess

from cli_helpers import CommandCase, svg, ROOT, FIX, PY


class Commands(CommandCase):
    def test_rules(self):
        rc, out = svg("good.svg", "--english-only", "--warn-instance-names")
        self.check("svg_check: 合规 SVG 通过", rc == 0 and out["ok"], out)

        rc, out = svg("bad_hard_rules.svg")
        text = " ".join(out["errors"])
        for key in (
            "xmlns",
            "<filter>",
            "<foreignObject>",
            "filter 属性",
            "#missing",
            "纯白背景",
        ):
            self.check(f"svg_check: 报出 {key}", key in text, text)
        self.check("svg_check: 坏 SVG 返回非零", rc != 0)

        rc, out = svg("bad_ratio_cjk.svg", "--english-only")
        text = " ".join(out["errors"])
        self.check("svg_check: 宽高比例不符", "比例不一致" in text, text)
        self.check("svg_check: CJK 文字", "CJK" in text, text)

        rc, out = svg("bad_hard_rules.svg", "--warn-instance-names")
        self.check(
            "svg_check: 实例名警告",
            any("u_core_inst" in w for w in out["warnings"]),
            out,
        )

    def test_css(self):
        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory) / "image.svg"

            def verify(content):
                tmp.write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                    + content
                    + "</svg>"
                )
                return svg(tmp, "--strict")[0] == 0

            rect = '<rect width="100%" height="100%" fill="white"/>'
            self.check(
                "CSS 白底",
                verify(
                    '<marker/><style>.bg {fill:white}</style><rect class="bg" width="100%" height="100%"/>'
                ),
            )
            plate = '<rect id="paper" class="bg page" width="100%" height="100%" fill="white"/>'
            for css, expected in [
                ("svg > g > rect.bg {fill:black}", False),
                (".bg.page {opacity:.3}", False),
                ("circle, g rect#paper.bg {fill-opacity:0}", False),
                ("svg > g > rect {width:50%}", False),
                ("svg > rect {fill:black}", True),
                (":root .page {fill:black!important;fill:white}", False),
                ("#paper {fill:white} .page.bg {fill:black}", True),
                ("rect {fill:black} rect {fill:white !important}", True),
                ("g {opacity:.5 !important}", False),
                ("rect {rx:5px}", False),
                ("rect {x:20%}", False),
                ("rect {opacity:100%;fill-opacity:100%}", True),
                ("g {visibility:hidden} rect {visibility:visible}", True),
                ("rect:first-child {fill:black}", False),
            ]:
                self.check(
                    css, verify(f"<style>{css}</style><g>{plate}</g>") == expected
                )
            for inline, expected in [
                ("fill:white", False),
                ("fill:white !IMPORTANT", True),
                ("fill:white !important; /* opacity */ opacity:0", False),
            ]:
                styled = plate.replace("<rect ", f'<rect style="{inline}" ')
                self.check(
                    inline,
                    verify("<style>.bg{fill:black !important}</style>" + styled)
                    == expected,
                )
            for attr in [
                'opacity="0"',
                'display="none"',
                'transform="translate(70)"',
                'visibility="hidden"',
                'fill-opacity=".4"',
            ]:
                self.check(attr, not verify(f"<g {attr}>{rect}</g>"))
            for tag in [
                "<style>circle{filter:blur(2px)}</style>",
                '<div xmlns="http://www.w3.org/1999/xhtml"/>',
            ]:
                self.check(tag, not verify(rect + tag))

    def test_missing_tool(self):
        r = subprocess.run(
            [
                PY,
                "scripts/cli.py", "validation", "svg",
                "--svg",
                FIX / "good.svg",
                "--strict",
                "--bbox-check",
            ],
            cwd=ROOT,
            capture_output=True,
            env={**os.environ, "PATH": ""},
        )
        self.check(
            "严格模式不能跳过边界检查",
            r.returncode != 0 and json.loads(r.stdout)["checks_skipped"] == ["bbox"],
        )
