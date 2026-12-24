"""核对分类图集中的定义、预览引用和局部坐标。"""

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "symbols"


class SymbolAssets(unittest.TestCase):
    def test_catalog(self):
        files = list(ASSETS.glob("*.svg"))
        self.assertEqual(len(files), 8)
        names = set()
        variants = set()
        for path in files:
            root = ET.parse(path).getroot()
            groups = root.findall("{*}defs/{*}g")
            self.assertTrue(groups)
            refs = [el.attrib["{http://www.w3.org/1999/xlink}href"]
                    for el in root.findall("{*}use")]
            self.assertCountEqual(refs, ["#" + g.attrib["id"] for g in groups])
            self.assertEqual(len(refs), len(set(refs)))
            for group in groups:
                self.assertEqual(len(group), 1)
                self.assertTrue(group.get("data-name-zh"))
                name = group.attrib["data-name"]
                variant = group.get("data-variant")
                if variant:
                    self.assertEqual(name, "Comparator")
                    self.assertNotIn(variant, variants)
                    variants.add(variant)
                else:
                    self.assertNotIn(name, names)
                    names.add(name)
                w = int(group.attrib["data-width"])
                h = int(group.attrib["data-height"])
                for attr in ("data-inputs", "data-outputs", "data-control"):
                    if attr == "data-control" and attr not in group.attrib:
                        continue
                    for point in group.attrib[attr].split(";"):
                        x, y = map(float, point.split(","))
                        self.assertTrue(0 <= x <= w and 0 <= y <= h, name)
                        self.assertTrue(x in (0, w) or y in (0, h), name)
        self.assertEqual(len(names), 40)
        self.assertEqual(variants, set("eq ne lt le gt ge multi selectable".split()))
