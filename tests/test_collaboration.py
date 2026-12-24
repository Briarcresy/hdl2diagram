"""用真实脚本和固定审查样本验证交接协议，不把测试样本当作实际的独立审查。"""

from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_structure import ROOT
from hdl2diagram.organization import presentation
from hdl2diagram.validation.architecture import check_coverage
from hdl2diagram.analysis.snapshot import snapshot

SCRIPTS = ROOT / "scripts"
STAGES = ROOT / "tests/fixtures/structure/stages.sv"
SVG = ROOT / "tests/fixtures/stages.presentation.svg"
P = "presentation"
D = "design"


def example(name):
    text = (ROOT / "references" / (name + ".md")).read_text(encoding="utf-8")
    return json.loads(text.split("```json\n")[1].split("```")[0])


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def put(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


class ArchitectureTest(unittest.TestCase):
    def setUp(self):
        self.view = example("organization/architecture_ir")
        self.request = {"scope": "stages", "job": self.view["job"]}
        self.sources = {STAGES.name: len(STAGES.read_bytes().splitlines())}

    def test_path_and_evidence(self):
        presentation.validate(self.view, self.request, self.sources)
        for item, key, value in [
            ([], "job", "another"),
            ([], "scope", "another"),
            ([], "focus", " "),
            ([], "main_path", ["lastHop", "firstHop"]),
            ([], "unknowns", None),
            (["checks"], "corner", ""),
            (["blocks", 0], "count", True),
            (["blocks", 0], "shared_by", ["pair1"]),
            (["blocks", 0], "id", "firstHop"),
            (["links", 0], "to", "missing"),
            (["links", 0], "rtl", []),
            (["links", 0], "rtl", ["../stages.sv:5"]),
            (["links", 0], "rtl", ["stages.sv:8-6"]),
            (["links", 0], "rtl", ["stages.sv:14-15"]),
        ]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                view = deepcopy(self.view)
                target = view
                for field in item:
                    target = target[field]
                target[key] = value
                presentation.validate(view, self.request, self.sources)

    def test_leaf_and_feedback(self):
        leaf = dict(self.view, blocks=self.view["blocks"][:1], links=[], main_path=[])
        presentation.validate(leaf, self.request, self.sources)
        self.view["blocks"][0].update(count=2, shared_by=["pair2", "pair3"])
        self.view["links"][1]["to"] = "pair1"
        presentation.validate(self.view, self.request, self.sources)

    def test_concepts_must_appear_on_the_drawing(self):
        check_coverage(self.view, SVG)
        with tempfile.TemporaryDirectory() as work:
            f = Path(work) / "bad.svg"
            for old, new in [
                ('id="pair1"', 'id="lost"'),
                ('data-to="pair2"', 'data-to="pair3"'),
                ('id="lastHop"', 'style="display:none" id="lastHop"'),
                ('<g id="lastHop">', '<g id="lastHop"/><g>'),
                ('<g id="lastHop">', '<defs><path id="lastHop"/></defs><g>'),
                ('<g id="lastHop">', '<g id="lastHop"><text>label</text></g><g>'),
            ]:
                with self.subTest(new=new), self.assertRaises(ValueError):
                    f.write_text(SVG.read_text().replace(old, new))
                    check_coverage(self.view, f)


class CollaborationTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.team = self.root / "team"
        self.rtl = self.root / "rtl"
        self.rtl.mkdir()
        shutil.copyfile(STAGES, self.rtl / "stages.sv")
        self.raw = self.root / "hardware.json"

    def script(self, script, *args, cwd=None, rc=0, env=None):
        result = subprocess.run(
            [sys.executable, SCRIPTS / "cli.py", *script.split(), *args],
            capture_output=True,
            text=True,
            cwd=cwd or self.root,
            env=env,
        )
        self.assertEqual(
            result.returncode, rc, result.stdout[:900] + result.stderr[:900]
        )
        return result.stdout

    def call(self, cmd, *args, **kwargs):
        return json.loads(
            self.script(
                "collaboration",
                cmd,
                "--team",
                self.team,
                "--rtl",
                self.rtl,
                *args,
                **kwargs,
            )
        )

    def start(self, mode=P, *args, rc=0, raw=False, analyst="analyst"):
        src = ["--ir", self.raw] if raw else ["--top", "stages", "--config", "默认参数"]
        return self.call(
            "init",
            "--mode",
            mode,
            "--goal",
            "查阅流水线",
            "--coordinator",
            "lead",
            "--agent",
            analyst,
            "--packets",
            self.root / "one",
            *src,
            *args,
            rc=rc,
        )

    def test_three_distinct_producers(self):
        self.start()
        packet = self.root / "one" / P / "architecture"
        put(packet / "out/architecture.json", dict(example("organization/architecture_ir"),
            job=read(packet / "in/request.json")["job"]))
        self.assertEqual(self.submit(packet, "analyst", rc=1)["status"], "blocked")
        self.submit(packet)
        self.next_round("two")
        drawing = self.root / "two" / P / "illustration"
        shutil.copyfile(SVG, drawing / "out/diagram.svg")
        for actor in ("analyst", "architecture"):
            self.assertEqual(self.submit(drawing, actor, rc=1)["status"], "blocked")
        self.assertEqual(self.submit(drawing)["status"], "received")

    def test_coordinator_only_accepts_work(self):
        self.assertIn("委派", self.start(analyst=" lead ", rc=1)["error"])
        self.assertFalse(self.team.exists())
        self.start()
        packet = self.root / "one" / P / "architecture"
        view = example("organization/architecture_ir")
        view.update(job=read(packet / "in/request.json")["job"])
        put(packet / "out/architecture.json", view)
        self.assertIn("协调者", self.submit(packet, "lead", rc=1)["error"])
        self.assertEqual(self.submit(packet)["status"], "received")

    def test_logical_default_keeps_delegation(self):
        result = self.start()
        self.assertEqual(result["preferred_isolation"], "logical")
        packet = self.root / "one" / P / "architecture"
        self.assertEqual(read(packet / "task.json")["role"], "architecture")
        self.assertEqual(self.architecture(packet)["isolation"], "logical")
        self.assertEqual(
            self.call("next")["actual_isolation"],
            {"presentation/architecture.json": "logical"},
        )

    def test_highest_available_and_actual_fallback(self):
        result = self.start(
            P,
            "--available-isolation",
            "worktree",
            "--available-isolation",
            "strict",
            "--available-isolation",
            "logical",
        )
        self.assertEqual(result["preferred_isolation"], "strict")
        packet = self.root / "one" / P / "architecture"
        view = dict(example("organization/architecture_ir"), job=result["job"])
        put(packet / "out/architecture.json", view)
        self.call(
            "submit", "--packet", packet, "--agent", "worker", "--isolation", "worktree"
        )
        state = self.call("next")
        self.assertEqual(
            state["actual_isolation"], {"presentation/architecture.json": "worktree"}
        )
        self.assertEqual(state["status"], "work")

    def test_worktree_over_logical(self):
        result = self.start(
            P, "--available-isolation", "logical", "--available-isolation", "worktree"
        )
        self.assertEqual(result["preferred_isolation"], "worktree")

    def next_round(self, name, **kwargs):
        return self.call("next", "--packets", self.root / name, **kwargs)["branches"]

    def submit(self, packet, agent=None, rc=0):
        return self.call(
            "submit", "--agent", agent or packet.name, "--packet", packet, rc=rc
        )

    def architecture(self, packet, **fields):
        view = example("organization/architecture_ir")
        view.update(job=read(packet / "in/request.json")["job"], **fields)
        put(packet / "out/architecture.json", view)
        return self.submit(packet)

    def review_packet(self, path, verdict="pass", stage="view"):
        task = read(path / "task.json")
        report = example("collaboration")
        report.update(role=task["role"], revision=task["revision"], verdict=verdict)
        if task["role"] == "visual":
            report = {k: report[k] for k in ("role", "revision", "verdict", "findings")}
            report.update(overview="全图按目标尺寸核对", detail="逐页检查信号标签")
        if verdict != "revise":
            report.update(findings=[])
            if task["role"] == "semantic":
                report["corner"] = "两条通路都没有复位分支，图上未误标清零。"
        else:
            report["findings"][0].update(stage=stage)
        if verdict == "partial":
            report.update(reason="测试样本未覆盖所有页面")
        put(path / task["output"], report)
        return path

    def draw(self, **fields):
        self.start()
        self.architecture(self.root / "one" / P / "architecture", **fields)
        self.next_round("two")
        illustration = self.root / "two" / P / "illustration"
        self.assertFalse((illustration / "project").exists())
        self.assertFalse((illustration / "in/hardware.json").exists())
        shutil.copyfile(SVG, illustration / "out/diagram.svg")
        self.submit(illustration)
        self.next_round("three")
        return self.root / "three" / P

    def test_inputs_are_separate_and_current(self):
        (self.rtl / "other.svg").write_text("old drawing")
        self.assertEqual(self.start(rc=1)["status"], "blocked")
        self.assertFalse(self.team.exists())
        (self.rtl / "other.svg").unlink()
        (self.rtl / "link.v").symlink_to(STAGES)
        with self.assertRaises(ValueError):
            snapshot(self.rtl)
        (self.rtl / "link.v").unlink()
        (self.rtl / "settings.svh").write_text("// a")
        self.start()
        self.assertEqual(self.call("next", "--strict", rc=1)["status"], "work")
        self.assertEqual(
            self.call("next", "--packets", self.team / "batch", rc=1)["status"],
            "blocked",
        )
        (self.rtl / "settings.svh").write_text("// b")
        self.assertEqual(self.call("next", rc=1)["status"], "blocked")
        (self.rtl / "settings.svh").write_text("// a")
        path = self.team / "request.json"
        put(path, dict(read(path), config="另一配置"))
        self.assertEqual(self.call("next", rc=1)["status"], "blocked")

    def test_submission_uses_only_expected_artifact(self):
        self.start()
        packet = self.root / "one" / P / "architecture"
        self.assertEqual(
            list((packet / "project").iterdir()), [packet / "project/stages.sv"]
        )
        task = read(packet / "task.json")
        put(packet / "task.json", dict(task, output="../request.json"))
        self.assertEqual(self.submit(packet, rc=1)["status"], "blocked")
        put(packet / "task.json", task)
        out = packet / task["output"]
        out.symlink_to(self.team / "request.json")
        self.assertEqual(self.submit(packet, rc=1)["status"], "blocked")
        out.unlink()
        (packet / "out/other.txt").touch()
        self.assertEqual(self.submit(packet, rc=1)["status"], "blocked")
        (packet / "out/other.txt").unlink()
        self.architecture(packet)
        self.assertEqual(self.submit(packet, rc=1)["status"], "blocked")
        f = self.team / P / "architecture.json"
        put(f, dict(read(f), focus="工作者未提交这份修改"))
        self.assertEqual(self.call("next", rc=1)["branches"][P]["stage"], "view")

    def test_reviewer_isolation_and_independence(self):
        root = self.draw()
        semantic, visual = root / "semantic", root / "visual"
        self.assertTrue((semantic / "project/stages.sv").exists())
        self.assertTrue((semantic / "in/presentation/architecture.json").exists())
        self.assertFalse((visual / "project").exists())
        self.assertEqual(
            {f.name for f in (visual / "in").rglob("*") if f.is_file()},
            {"request.json", "diagram.svg"},
        )
        self.review_packet(semantic)
        for actor in ("lead", "analyst", "architecture", "illustration"):
            self.assertEqual(self.submit(semantic, actor, rc=1)["status"], "blocked")
        self.submit(semantic)
        pending = self.next_round("remaining")[P]
        self.assertEqual([x["role"] for x in pending["tasks"]], ["visual"])
        self.assertFalse(list((self.root / "remaining").rglob("semantic.json")))
        self.review_packet(visual)
        self.assertEqual(self.submit(visual, "semantic", rc=1)["status"], "blocked")
        self.submit(visual)
        expected = "ready" if shutil.which("inkscape") else "partial"
        result = self.call("next", "--strict", rc=int(expected != "ready"))
        self.assertEqual(result["status"], expected, result)
        self.assertEqual(len(result["actual_isolation"]), 4)
        self.assertEqual(set(result["actual_isolation"].values()), {"logical"})
        skipped = self.call("next", "--strict", env=dict(os.environ, PATH=""), rc=1)
        self.assertEqual(skipped["status"], "partial")

    def test_revision_bound_feedback_and_rework(self):
        root = self.draw()
        self.submit(self.review_packet(root / "visual", "revise", "drawing"))
        self.submit(self.review_packet(root / "semantic", "revise", "view"))
        old = self.call("next", rc=1)["branches"][P]
        self.assertEqual((old["stage"], len(old["findings"])), ("view", 2))
        self.next_round("four", rc=1)
        fixer = self.root / "four" / P / "architecture"
        self.assertEqual(read(fixer / "task.json")["feedback"], old["findings"])
        prior = fixer / "in/presentation/architecture.json"
        self.assertTrue(prior.is_file())
        self.architecture(fixer, focus="更正主路径")
        (saved,) = (self.team / "history").glob("*/architecture.json")
        self.assertEqual(saved.read_bytes(), prior.read_bytes())
        self.next_round("five")
        self.assertEqual(
            self.submit(self.root / "two" / P / "illustration", rc=1)["status"],
            "blocked",
        )
        packet = self.root / "five" / P / "illustration"
        shutil.copyfile(SVG, packet / "out/diagram.svg")
        self.submit(packet)
        new = self.next_round("six")[P]
        self.assertNotEqual(new["revision"], old["revision"])
        self.assertEqual(len(new["tasks"]), 2)
        self.assertEqual(self.submit(root / "semantic", rc=1)["status"], "blocked")

    def test_drawing_only_rework_archives_and_rechecks(self):
        root = self.draw()
        self.submit(self.review_packet(root / "semantic"))
        self.submit(self.review_packet(root / "visual", "revise", "drawing"))
        before = self.next_round("repair", rc=1)[P]
        packet = self.root / "repair" / P / "illustration"
        self.assertEqual(before["stage"], "drawing")
        self.assertFalse((packet / "project").exists())
        self.assertFalse(list(packet.rglob("semantic.json")))
        self.assertTrue((packet / "in" / before["candidate"]).is_file())
        out = packet / "out/diagram.svg"
        shutil.copyfile(SVG, out)
        self.assertEqual(self.submit(packet, rc=1)["status"], "blocked")
        out.write_text(SVG.read_text().replace("#183650", "#1b3348"))
        self.submit(packet)
        after = self.next_round("recheck")[P]
        self.assertEqual(before["candidate"], after["candidate"])
        self.assertNotEqual(before["revision"], after["revision"])
        self.assertEqual(len(after["tasks"]), 2)
        self.assertEqual(len(list((self.team / "history").glob("*/diagram.svg"))), 1)
        self.assertFalse(list((self.root / "recheck").rglob("history")))

    def test_missing_concept_routes_to_illustration(self):
        self.start()
        self.architecture(self.root / "one" / P / "architecture")
        self.next_round("two")
        packet = self.root / "two" / P / "illustration"
        (packet / "out/diagram.svg").write_text(
            SVG.read_text().replace('id="pair1"', 'id="lost"')
        )
        self.submit(packet)
        state = self.next_round("fix", rc=1)[P]
        self.assertEqual(state["stage"], "drawing")
        result = self.root / "fix" / P / "illustration"
        self.assertIn("pair1", read(result / "task.json")["feedback"])
        self.assertFalse(list((result / "in").rglob("*.svg")))
        shutil.copyfile(SVG, result / "out/diagram.svg")
        self.submit(result)
        self.assertEqual(len(self.next_round("again")[P]["tasks"]), 2)

    def test_partial_even_when_reviewers_return(self):
        root = self.draw(unknowns=["接口未核实"])
        self.submit(self.review_packet(root / "semantic"))
        self.submit(self.review_packet(root / "visual", "partial"))
        result = self.call("next", "--strict", rc=1)["branches"][P]
        self.assertEqual(result["status"], "partial")
        self.assertTrue(
            {"接口未核实", "测试样本未覆盖所有页面"} <= set(result["limitations"])
        )

    def test_bad_reports_are_not_approvals(self):
        root = self.draw()
        packet = self.review_packet(root / "visual")
        path = packet / "out/visual.json"
        put(path, dict(read(path), detail=""))
        self.submit(packet)
        self.assertEqual(self.call("next", rc=1)["branches"][P]["stage"], "review")

    def parse(self):
        if not shutil.which("verilator"):
            self.skipTest("缺少 Verilator")
        self.script(
            "analysis verilog",
            "--top",
            "stages",
            "--snapshot-root",
            self.rtl,
            self.rtl,
            "-o",
            self.raw,
        )

    def test_parallel_modes_share_hardware_but_not_failures(self):
        self.parse()
        branches = self.start("both", raw=True)["branches"]
        self.assertEqual(set(branches), {D, P})
        structure = self.root / "one" / D / "structure"
        arch = self.root / "one" / P / "architecture"
        self.assertEqual(
            (structure / "in/hardware.json").read_bytes(),
            (arch / "in/hardware.json").read_bytes(),
        )
        self.script(
            "organization design",
            "--ir",
            "in/hardware.json",
            "--scope",
            "stages",
            "-o",
            "out/view.json",
            cwd=structure,
        )
        self.submit(structure)
        self.architecture(arch, main_path=["bad"])
        states = self.next_round("two", rc=1)
        self.assertEqual(states[P]["stage"], "view")
        schematic = self.root / "two" / D / "schematic"
        self.assertFalse((schematic / "in/hardware.json").exists())
        self.script(
            "visualization schematic",
            "--view",
            "in/design/view.json",
            "-o",
            "out/diagram.svg",
            cwd=schematic,
        )
        self.submit(schematic)
        state = self.next_round("three", rc=1)[D]
        self.assertEqual({t["role"] for t in state["tasks"]}, {"semantic", "visual"})
        self.assertTrue(
            (self.root / "three" / D / "semantic/in/hardware.json").is_file()
        )
        (self.team / "hardware.json").write_text("{}")
        self.assertEqual(self.call("next", rc=1)["status"], "blocked")

    def test_both_modes_require_four_reports(self):
        self.parse()
        self.start("both", raw=True)
        structure = self.root / "one" / D / "structure"
        self.architecture(self.root / "one" / P / "architecture")
        self.script(
            "organization design",
            "--ir",
            "in/hardware.json",
            "-o",
            "out/view.json",
            cwd=structure,
        )
        self.submit(structure)
        self.next_round("two")
        schematic = self.root / "two" / D / "schematic"
        self.script(
            "visualization schematic",
            "--view",
            "in/design/view.json",
            "-o",
            "out/diagram.svg",
            cwd=schematic,
        )
        drawing = self.root / "two" / P / "illustration"
        shutil.copyfile(SVG, drawing / "out/diagram.svg")
        self.submit(schematic)
        self.submit(drawing)
        states = self.next_round("three")
        self.assertNotEqual(states[P]["revision"], states[D]["revision"])
        root = self.root / "three"
        for mode, role in ((P, "visual"), (D, "semantic"), (P, "semantic")):
            self.submit(self.review_packet(root / mode / role))
        pending = self.call("next", "--strict", rc=1)
        self.assertEqual(pending["status"], "work")
        self.assertEqual(pending["branches"][D]["tasks"][0]["role"], "visual")
        self.submit(self.review_packet(root / D / "visual", "partial"))
        self.assertEqual(self.call("next", "--strict", rc=1)["status"], "partial")
        incomplete = self.next_round("followup")
        self.assertEqual([t["role"] for t in incomplete[D]["tasks"]], ["visual"])
        self.assertNotIn("tasks", incomplete[P])
        self.submit(self.review_packet(self.root / "followup" / D / "visual"))
        expected = "ready" if shutil.which("inkscape") else "partial"
        final = self.call("next", "--strict", rc=int(expected != "ready"))
        self.assertEqual(final["status"], expected, final)

    def test_disputed_analysis_stops_both_branches(self):
        self.parse()
        self.start("both", raw=True)
        self.architecture(self.root / "one" / P / "architecture")
        self.next_round("two")
        packet = self.root / "two" / P / "illustration"
        shutil.copyfile(SVG, packet / "out/diagram.svg")
        self.submit(packet)
        self.next_round("three")
        root = self.root / "three" / P
        self.submit(self.review_packet(root / "semantic", "revise", "analysis"))
        rejected = self.next_round("four", rc=1)
        self.assertEqual({b["stage"] for b in rejected.values()}, {"analysis"})
        self.assertFalse((self.root / "four").exists())

    def test_scope_nested_list_and_includes(self):
        if not shutil.which("verilator"):
            self.skipTest("缺少 Verilator")
        src = self.rtl / "src"
        src.mkdir()
        (self.rtl / "stages.sv").rename(src / "stages.sv")
        (self.rtl / "rtl.f").write_text("-f src/body.f\n")
        (src / "body.f").write_text("-D TEST -I . stages.sv\n")
        self.script(
            "analysis verilog",
            "--top",
            "stages",
            "--snapshot-root",
            self.rtl,
            "-f",
            self.rtl / "rtl.f",
            "-o",
            self.raw,
        )
        raw = read(self.raw)
        self.assertEqual(raw["snapshot"]["base"], "src")
        self.assertEqual(raw["config"]["defines"], ["TEST"])
        self.start(D, "--scope", "stages.second", raw=True)
        self.assertEqual(read(self.team / "request.json")["scope"], "stages.second")
        (src / "body.f").write_text("-f ../../forbidden.f\n")
        self.script(
            "analysis verilog", "-f", self.rtl / "rtl.f", "--snapshot-root", self.rtl, rc=1
        )
        self.assertEqual(self.call("next", rc=1)["status"], "blocked")

    def test_book_and_scope(self):
        self.parse()
        self.start(D, "--book", "--recursive", "--page-size", "2", raw=True)
        path = self.root / "one" / D / "structure"
        self.script(
            "organization book",
            "--ir",
            "in/hardware.json",
            "--recursive",
            "--page-size",
            "2",
            "--save-view",
            "out/view.json",
            cwd=path,
        )
        self.assertEqual(self.submit(path, "analyst", rc=1)["status"], "blocked")
        self.submit(path)
        self.next_round("two")
        path = self.root / "two" / D / "schematic"
        self.assertFalse((path / "in/hardware.json").exists())
        self.script("visualization book", "--view", "in/design/view.json", "-o", "out/book", cwd=path)
        for actor in ("analyst", "structure"):
            self.assertEqual(self.submit(path, actor, rc=1)["status"], "blocked")
        self.submit(path)
        branch = self.next_round("three")[D]
        folder = self.team / branch["candidate"]
        self.assertGreater(len(list(folder.glob("*.svg"))), 1)
        (folder / "index.md").write_text("invalid")
        self.assertEqual(self.call("next", rc=1)["branches"][D]["stage"], "drawing")

    def test_ir_is_bound_to_real_snapshot(self):
        self.parse()
        old = read(self.raw)
        put(self.raw, {k: v for k, v in old.items() if k != "snapshot"})
        self.assertEqual(self.start(D, raw=True, rc=1)["status"], "blocked")
        put(self.raw, dict(old, config={"defines": ["OTHER"], "incdirs": []}))
        self.assertEqual(self.start(D, raw=True, rc=1)["status"], "blocked")
        put(self.raw, old)
        (self.rtl / "stages.sv").write_bytes(STAGES.read_bytes() + b"\n")
        self.assertEqual(self.start(D, raw=True, rc=1)["status"], "blocked")
        self.assertFalse(self.team.exists())
        self.script(
            "analysis verilog",
            "--snapshot-root",
            self.rtl,
            STAGES,
            "--top",
            "stages",
            "-o",
            self.root / "bad.json",
            rc=1,
        )
        self.script(
            "analysis verilog",
            "--snapshot-root",
            self.rtl,
            self.rtl,
            "-o",
            self.rtl / "bad.json",
            rc=2,
        )
        self.assertFalse((self.rtl / "bad.json").exists())
