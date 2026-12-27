"""检查阶段依赖、阅读清单及局部硬件查询。"""

import ast
from graphlib import TopologicalSorter
from importlib.util import resolve_name
from pathlib import Path
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from hdl2diagram.collaboration import guides, packets  # noqa: E402
from hdl2diagram.ir.query import query  # noqa: E402


class Boundaries(unittest.TestCase):
    def test_imports(self):
        base = {"common", "ir"}
        stages = {"hdl", "svg"}
        allowed = {
            "common": set(),
            "ir": {"common"},
            "validation": base | stages,
            "collaboration": base | stages | {"validation"},
            **{s: base for s in stages},
        }
        entries = {p.stem for p in SCRIPTS.glob("*.py")}
        graph = TopologicalSorter()
        for file in (SCRIPTS / "hdl2diagram").rglob("*.py"):
            src = ".".join(
                file.relative_to(SCRIPTS).with_suffix("").parts
            ).removesuffix(".__init__")
            package = src if file.stem == "__init__" else src.rpartition(".")[0]
            for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
                if isinstance(node, ast.ImportFrom):
                    name = resolve_name("." * node.level + (node.module or ""), package)
                    imports = [name + "." + alias.name for alias in node.names]
                elif isinstance(node, ast.Import):
                    imports = [alias.name for alias in node.names]
                else:
                    continue
                for name in imports:
                    self.assertNotIn(name.split(".")[0], entries | {"scripts"}, src)
                    if not name.startswith("hdl2diagram."):
                        continue
                    origin, dest = src.split(".")[1], name.split(".")[1]
                    self.assertIn(dest, allowed[origin] | {origin}, f"{src} -> {name}")
                    path = SCRIPTS.joinpath(*name.split("."))
                    graph.add(
                        src,
                        name
                        if path.with_suffix(".py").exists() or path.is_dir()
                        else name.rpartition(".")[0],
                    )
        graph.prepare()

    def test_reading_list(self):
        for ref in guides.TOPICS.values():
            self.assertTrue(guides.section(ref).startswith("#"), ref)
        self.assertEqual(
            set(guides.ROLES),
            {"coordinator", "architecture", "illustration", "semantic", "visual"},
        )
        for role in guides.ROLES:
            plan = guides.reading(role)
            self.assertTrue(plan["read_first"])
            self.assertEqual(plan["stage"], role)
            self.assertTrue(
                set(plan["read_first"]).isdisjoint(plan["read_on_demand"].values())
            )
            if role == "coordinator":
                continue
            task = packets.local_task(
                "job", dict(role=role, inputs=[], output="test.json")
            )
            for field, value in plan.items():
                self.assertEqual(task[field], value)
        first = guides.reading("architecture")["read_first"]
        for topic in ("abstraction", "architecture"):
            self.assertIn(guides.TOPICS[topic], first)
        self.assertNotIn(
            "flowchart",
            "".join(
                guides.section(ref)
                for ref in guides.reading("coordinator")["read_first"]
            ),
        )
        for solo in (True, False):
            for role, optional in (("architecture", "frontends"), ("illustration", "zoom")):
                plan = guides.reading(role, solo)
                self.assertNotIn(guides.TOPICS[optional], plan["read_first"])
                self.assertEqual(plan["read_on_demand"][optional], guides.TOPICS[optional])
            first = guides.reading("architecture", solo)["read_first"]
            self.assertIn(guides.TOPICS["abstraction"], first)
            first = guides.reading("illustration", solo)["read_first"]
            for topic in ("composition", "hierarchy", "examples", "symbol-use", "ports", "drawing"):
                self.assertIn(guides.TOPICS[topic], first)
            for topic in ("composition", "hierarchy"):
                self.assertLess(
                    first.index(guides.TOPICS[topic]), first.index(guides.TOPICS["examples"])
                )
            if not solo:
                self.assertIn(guides.TOPICS["ids"], first)
        for role in ("architecture", "illustration"):
            for ref in guides.reading(role, True)["read_first"]:
                self.assertNotIn("collaboration.md", ref)

    def test_section_boundaries(self):
        text = guides.section(guides.TOPICS["drawing"])
        self.assertNotIn('<a id="review">', text)
        self.assertNotIn(
            "cli.py collaboration", guides.section(guides.TOPICS["frontends"])
        )


class Queries(unittest.TestCase):
    def setUp(self):
        children = [
            dict(instance_name=f"g[{i}].u", module_type="PE_8", orig_module_type="PE")
            for i in range(2)
        ]
        self.raw = dict(
            schema_version="2.1",
            top_module="T",
            modules={
                "T": dict(kind="MODULE", ports=[], instances=children),
                "PE_8": dict(kind="MODULE", ports=[], instances=[]),
            },
            scopes={
                "T": dict(edges=[dict(net="q"), dict(net="q2")]),
                "PE_8": dict(edges=[]),
            },
        )

    def test_instances(self):
        first = query(self.raw, target="PE", limit=1)
        self.assertEqual(first["items"][0]["path"], "T.g[0].u")
        second = query(self.raw, target="PE_8", offset=first["next_offset"])
        self.assertEqual(second["items"][0]["path"], "T.g[1].u")
        self.assertIsNone(second["next_offset"])
        self.assertEqual(query(self.raw, scope="T.g[1].u")["children"], 0)

    def test_local_only(self):
        self.assertEqual(query(self.raw, trace="q")["items"], [dict(net="q")])
        self.assertEqual(query(self.raw, scope="T.g[1].u", trace="q")["items"], [])
        self.assertEqual(len(query(self.raw, connections="T")["items"]), 2)
        for kw in [dict(scope="T.bad"), dict(limit=201), dict(offset=-1)]:
            with self.assertRaises(ValueError):
                query(self.raw, **kw)

    def test_static(self):
        self.raw["schema_version"] = "2.0"
        self.assertIn("静态", query(self.raw)["notice"])
        for kw in [dict(trace="q"), dict(target="PE"), dict(connections="T")]:
            with self.assertRaises(ValueError):
                query(self.raw, **kw)
