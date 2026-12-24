import unittest
import shutil
import tempfile
from pathlib import Path

from cli_helpers import CommandCase, svg


class Commands(CommandCase):
    @unittest.skipUnless(shutil.which("inkscape"), "缺少所需外部工具")
    def test_layout(self):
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
            verify(
                rect
                + '<rect id="box" width="10" height="10"/><text data-box="box" x="20" y="50" font-size="16">Test</text><line x1="0" x2="99" y1="45" y2="45" stroke="black"/>'
            )
            rc, report = svg(tmp, "--bbox-check", "--strict")
            self.check(
                "文字出框与压线",
                rc != 0
                and all(
                    any(term in w for w in report["warnings"])
                    for term in ("所属框", "穿过文字")
                ),
                report,
            )

            def routes(content):
                verify(rect + content)
                _, report = svg(tmp, "--bbox-check")
                self.check(
                    "几何检查正常执行",
                    not report["errors"] and not report["checks_skipped"],
                    report,
                )
                return " ".join(report["warnings"])

            boxes = '<rect id="src" data-role="module" y="40" width="10" height="20"/><rect id="dst" data-role="module" x="80" y="40" width="20" height="20"/>'

            def path(d):
                return f'<g transform="translate(10 10)"><g transform="scale(2)"><path id="wire" data-from="src" data-to="dst" d="{d}" stroke="black" fill="none"/></g></g>'

            self.check(
                "相对折线与嵌套变换贴边",
                not routes(boxes + path("m0 20 h10 v-5 H25 l0 5 10 0")),
            )
            self.check("箭头悬空", "悬空" in routes(boxes + path("M0 20 L30 20")))
            self.check("箭头伸入", "伸入框内" in routes(boxes + path("M0 20 H40")))
            self.check(
                "穿过无关模块",
                "穿过无关模块"
                in routes(
                    boxes
                    + path("M0 20 H35")
                    + '<rect data-role="module" x="40" y="40" width="20" height="20"/>'
                ),
            )
            label = '<text x="30" y="54" font-size="12">Data</text>'
            poly = '<polyline points="10,20 10,50 80,50" fill="none" stroke="black"/>'
            plate = '<rect x="20" y="36" width="55" height="24" fill="white"/>'
            self.check("折线路径压字", "穿过文字" in routes(path("M0 20 H35") + label))
            self.check(
                "底板在连线下方仍压字", "穿过文字" in routes(plate + poly + label)
            )
            self.check("底板遮挡连线", not routes(poly + plate + label))
            group = '<rect x="10" y="20" width="30" height="20" data-row="pe" data-size="cell"/>'
            self.check(
                "同行与等尺寸",
                not routes(
                    group
                    + '<rect x="50" y="20" width="30" height="20" data-row="pe" data-size="cell"/>'
                ),
            )
            issues = routes(
                group
                + '<rect x="50" y="23" width="28" height="20" data-row="pe" data-size="cell"/>'
            )
            self.check("同组矩形偏差", "未对齐" in issues and "尺寸不一致" in issues)
            self.check(
                "同列偏差",
                "左边未对齐"
                in routes(
                    group.replace("data-row", "data-col")
                    + group.replace("data-row", "data-col").replace('x="10"', 'x="13"')
                ),
            )
            self.check("原路折返", "折返" in routes(boxes + path("M0 20 H20 h-10 H35")))
            panel = '<rect id="panel" width="90" height="90" fill="#fff"/><text x="12" y="44" fill="#aaa" data-box="panel">PE</text>'
            self.check("低对比度", "对比度" in routes(panel))
            self.check(
                "深色文字", "对比度" not in routes(panel.replace("#aaa", "#123456"))
            )
            self.check(
                "显式样式覆盖时跳过估算",
                "对比度" not in routes("<style>text{fill:black}</style>" + panel),
            )
            rc, report = svg("good.svg", "--bbox-check", "--strict")
            self.check("合规图严格边界检查", rc == 0, report)
