"""跨页和子层检查必须使用完整实例路径，包括同名生成实例与特化宽度。"""

import shutil
from pathlib import Path
import tempfile
import unittest
from test_structure import parse
from hdl2diagram.collaboration.book import build_book, filename, index, inspect_book, publish


@unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
class BookTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name) / "drawings"
        self.raw = parse("paths")
        self.pages = build_book(self.raw, recursive=True, size=3)

    def test_chinese_book(self):
        report = publish(self.pages, self.folder, bbox=False, lang="zh")
        self.assertEqual(report["status"], "partial", report)
        page = (self.folder / filename(1)).read_text()
        self.assertIn("模块互联", page)
        self.assertIn("模块实例", page)
        self.assertNotIn("Module instance", page)

    def test_scope(self):
        sub = build_book(self.raw, "paths.lane[1].other.dst", True)
        self.assertEqual(len(sub), 1)
        self.assertEqual(sub[0]["params"], ["W = 2"])
        with self.assertRaises(ValueError):
            build_book(self.raw, size=0)

    def test_complete(self):
        pages = self.pages
        self.assertEqual(len(pages), 8)
        self.assertEqual([len(v["nodes"]) for v in pages[:3]], [3, 2, 2])
        self.assertEqual(len({v["scope"] for v in pages}), 6)
        for page in pages:
            for node in page["nodes"]:
                if node["kind"] == "instance":
                    child = pages[node["child_page"] - 1]
                    self.assertEqual(child["scope"], page["scope"] + "." + node["name"])
                    self.assertEqual(node["params"], child["params"])
        report = publish(pages, self.folder, bbox=False)
        self.assertEqual(report["status"], "partial")
        self.assertEqual(len(list(self.folder.glob("*.svg"))), 8)
        with self.assertRaises(FileExistsError):
            publish(pages, self.folder, bbox=False)
        if shutil.which("inkscape"):
            self.assertEqual(inspect_book(pages, self.folder)["status"], "verified")
        idx = self.folder / "index.md"
        idx.write_text(idx.read_text().replace("lane[0].src", "lane[1].src"))
        with self.assertRaisesRegex(ValueError, "目录"):
            inspect_book(pages, self.folder, False)

    def test_pending_index(self):
        pages = build_book(parse("xrefs"))
        self.assertIn("待核实的 RTL", index(pages))
        self.assertIn("u.hidden", index(pages))
        self.assertNotIn("待核实的 RTL", index(self.pages))

    def test_bad_references(self):
        publish(self.pages, self.folder, bbox=False)
        svg = self.folder / filename(1)
        text = svg.read_text()
        self.assertIn("→", text)
        svg.write_text(text.replace("→   p.", "→   p.9", 1))
        report = inspect_book(self.pages, self.folder, False)
        self.assertEqual(report["status"], "failed")
        self.assertIn("跨页引用", str(report))
        svg.write_text(text.replace(">p.", ">p.9", 1))
        self.assertEqual(
            inspect_book(self.pages, self.folder, False)["status"], "failed"
        )
        svg.rename(svg.with_suffix(".missing"))
        with self.assertRaisesRegex(ValueError, "缺失"):
            inspect_book(self.pages, self.folder, False)


if __name__ == "__main__":
    unittest.main()
