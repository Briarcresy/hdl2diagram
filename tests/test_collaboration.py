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
from hdl2diagram.validation.architecture import validate
from hdl2diagram.validation.coverage import check_coverage
from hdl2diagram.common.svg import safe_root
from hdl2diagram.hdl.snapshot import snapshot

SCRIPTS = ROOT / "scripts"
STAGES = ROOT / "tests/fixtures/structure/stages.sv"
SVG = ROOT / "tests/fixtures/stages.svg"


def example(name):
    text = (ROOT / "references" / (name + ".md")).read_text(encoding="utf-8")
    return json.loads(text.split("```json\n")[1].split("```")[0])


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def put(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


class ArchitectureTest(unittest.TestCase):
    def setUp(self):
        self.view = example("architecture/ir")
        self.request = {
            "scope": "stages",
            "job": self.view["job"],
            "config": "默认参数",
        }
        self.sources = {STAGES.name: len(STAGES.read_bytes().splitlines())}

    def test_path_and_evidence(self):
        validate(self.view, self.request, self.sources)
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
                validate(view, self.request, self.sources)

    def test_leaf_and_feedback(self):
        leaf = dict(self.view, blocks=self.view["blocks"][:1], links=[], main_path=[])
        validate(leaf, self.request, self.sources)
        self.view["blocks"][0].update(count=2, shared_by=["pair2", "pair3"])
        self.view["links"][1]["to"] = "pair1"
        validate(self.view, self.request, self.sources)

    def test_concepts_must_appear_on_the_drawing(self):
        check_coverage(self.view, safe_root(SVG.read_bytes()))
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
                    check_coverage(self.view, safe_root(f.read_bytes()))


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
                "team",
                cmd,
                "--team",
                self.team,
                "--rtl",
                self.rtl,
                *args,
                **kwargs,
            )
        )

    def start(self, *args, lang="en", rc=0, raw=False, infer=False):
        src = ["--ir", self.raw] if raw else ["--top", "stages", "--config", "默认参数"]
        if infer:
            src = []
        return self.call(
            "init",
            *(["--lang", lang] if lang else []),
            "--goal",
            "查阅流水线",
            "--coordinator",
            "lead",
            "--packets",
            self.root / "one",
            *src,
            *args,
            rc=rc,
        )

    def test_architect_resolves_unspecified_inputs(self):
        state = self.start(infer=True)
        packet = self.root / "one/architecture"
        self.assertEqual([task["role"] for task in state["tasks"]], ["architecture"])
        self.assertEqual(read(packet / "in/request.json")["version"], "team/4")
        self.assertEqual(
            read(packet / "task.json")["inputs"], ["in/request.json", "project"]
        )
        self.architecture(packet)
        missing = self.next_round("fix", rc=1)
        self.assertEqual(missing["stage"], "architecture")
        self.assertIn("config", missing["error"])
        self.architecture(self.root / "fix/architecture", config="默认参数，无额外宏")
        self.next_round("two")
        draw = self.root / "two/illustration"
        view = read(draw / "in/architecture.json")
        self.assertEqual(
            (view["scope"], view["config"]), ("stages", "默认参数，无额外宏")
        )
        self.assertFalse((draw / "project").exists())
        shutil.copyfile(SVG, draw / "out/diagram.svg")
        self.submit(draw)
        self.next_round("three")
        for role in ("semantic", "visual"):
            self.submit(self.review_packet(self.root / "three" / role))
        self.assertIn(self.call("next")["status"], ("ready", "partial"))

    def test_explicit_scope_without_top(self):
        self.start("--scope", "stages.second", infer=True)
        req = read(self.team / "request.json")
        self.assertEqual(req["top"], "stages")
        self.architecture(self.root / "one/architecture", config="默认参数")
        self.assertEqual(self.call("next", rc=1)["stage"], "architecture")

    def test_legacy_team_requires_reinitialization(self):
        self.start()
        req = self.team / "request.json"
        put(req, dict(read(req), version="team/3"))
        self.assertEqual(self.call("next", rc=1)["status"], "blocked")

    def test_architect_cannot_override_config(self):
        self.start()
        self.architecture(self.root / "one/architecture", config="启用额外宏")
        self.assertEqual(self.call("next", rc=1)["stage"], "architecture")

    def test_two_distinct_producers(self):
        self.start()
        packet = self.root / "one" / "architecture"
        put(
            packet / "out/architecture.json",
            dict(
                example("architecture/ir"),
                job=read(packet / "in/request.json")["job"],
            ),
        )
        self.submit(packet)
        self.next_round("two")
        drawing = self.root / "two" / "illustration"
        shutil.copyfile(SVG, drawing / "out/diagram.svg")
        for actor in ("lead", "architecture"):
            self.assertEqual(self.submit(drawing, actor, rc=1)["status"], "blocked")
        self.assertEqual(self.submit(drawing)["status"], "received")

    def test_coordinator_only_accepts_work(self):
        self.start()
        packet = self.root / "one" / "architecture"
        view = example("architecture/ir")
        view.update(job=read(packet / "in/request.json")["job"])
        put(packet / "out/architecture.json", view)
        self.assertIn("协调者", self.submit(packet, "lead", rc=1)["error"])
        self.assertEqual(self.submit(packet)["status"], "received")

    def test_logical_default_keeps_delegation(self):
        result = self.start()
        self.assertEqual(result["preferred_isolation"], "logical")
        packet = self.root / "one" / "architecture"
        self.assertEqual(read(packet / "task.json")["role"], "architecture")
        self.assertEqual(self.architecture(packet)["isolation"], "logical")
        self.assertEqual(
            self.call("next")["actual_isolation"],
            {"architecture.json": "logical"},
        )

    def test_highest_available_and_actual_fallback(self):
        result = self.start(
            "--available-isolation",
            "worktree",
            "--available-isolation",
            "strict",
            "--available-isolation",
            "logical",
        )
        self.assertEqual(result["preferred_isolation"], "strict")
        packet = self.root / "one" / "architecture"
        view = dict(example("architecture/ir"), job=result["job"])
        put(packet / "out/architecture.json", view)
        self.call(
            "submit", "--packet", packet, "--agent", "worker", "--isolation", "worktree"
        )
        state = self.call("next")
        self.assertEqual(state["actual_isolation"], {"architecture.json": "worktree"})
        self.assertEqual(state["status"], "work")

    def test_worktree_over_logical(self):
        result = self.start(
            "--available-isolation", "logical", "--available-isolation", "worktree"
        )
        self.assertEqual(result["preferred_isolation"], "worktree")

    def next_round(self, name, **kwargs):
        return self.call("next", "--packets", self.root / name, **kwargs)

    def submit(self, packet, agent=None, rc=0):
        return self.call(
            "submit", "--agent", agent or packet.name, "--packet", packet, rc=rc
        )

    def architecture(self, packet, **fields):
        view = example("architecture/ir")
        view.update(job=read(packet / "in/request.json")["job"], **fields)
        put(packet / "out/architecture.json", view)
        return self.submit(packet)

    def review_packet(self, path, verdict="pass", stage="architecture"):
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
        self.architecture(self.root / "one" / "architecture", **fields)
        self.next_round("two")
        illustration = self.root / "two" / "illustration"
        self.assertFalse((illustration / "project").exists())
        self.assertFalse((illustration / "in/hardware.json").exists())
        shutil.copyfile(SVG, illustration / "out/diagram.svg")
        self.submit(illustration)
        self.next_round("three")
        return self.root / "three"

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
        packet = self.root / "one" / "architecture"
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
        f = self.team / "architecture.json"
        put(f, dict(read(f), focus="工作者未提交这份修改"))
        self.assertEqual(self.call("next", rc=1)["stage"], "architecture")

    def test_reviewer_isolation_and_independence(self):
        root = self.draw()
        semantic, visual = root / "semantic", root / "visual"
        self.assertTrue((semantic / "project/stages.sv").exists())
        self.assertTrue((semantic / "in/architecture.json").exists())
        self.assertFalse((visual / "project").exists())
        self.assertEqual(
            {f.name for f in (visual / "in").rglob("*") if f.is_file()},
            {"request.json", "diagram.svg"},
        )
        self.review_packet(semantic)
        for actor in ("lead", "architecture", "illustration"):
            self.assertEqual(self.submit(semantic, actor, rc=1)["status"], "blocked")
        self.submit(semantic)
        pending = self.next_round("remaining")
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
        self.submit(self.review_packet(root / "visual", "revise", "illustration"))
        self.submit(self.review_packet(root / "semantic", "revise", "architecture"))
        old = self.call("next", rc=1)
        self.assertEqual((old["stage"], len(old["findings"])), ("architecture", 2))
        self.next_round("four", rc=1)
        fixer = self.root / "four" / "architecture"
        self.assertEqual(read(fixer / "task.json")["feedback"], old["findings"])
        prior = fixer / "in/architecture.json"
        self.assertTrue(prior.is_file())
        self.architecture(fixer, focus="更正主路径")
        (saved,) = (self.team / "history").glob("*/architecture.json")
        self.assertEqual(saved.read_bytes(), prior.read_bytes())
        self.next_round("five")
        self.assertEqual(
            self.submit(self.root / "two" / "illustration", rc=1)["status"],
            "blocked",
        )
        packet = self.root / "five" / "illustration"
        shutil.copyfile(SVG, packet / "out/diagram.svg")
        self.submit(packet)
        new = self.next_round("six")
        self.assertNotEqual(new["revision"], old["revision"])
        self.assertEqual(len(new["tasks"]), 2)
        self.assertEqual(self.submit(root / "semantic", rc=1)["status"], "blocked")

    def test_drawing_only_rework_archives_and_rechecks(self):
        root = self.draw()
        self.submit(self.review_packet(root / "semantic"))
        self.submit(self.review_packet(root / "visual", "revise", "illustration"))
        before = self.next_round("repair", rc=1)
        packet = self.root / "repair" / "illustration"
        self.assertEqual(before["stage"], "illustration")
        self.assertFalse((packet / "project").exists())
        self.assertFalse(list(packet.rglob("semantic.json")))
        self.assertTrue((packet / "in" / before["candidate"]).is_file())
        out = packet / "out/diagram.svg"
        shutil.copyfile(SVG, out)
        self.assertEqual(self.submit(packet, rc=1)["status"], "blocked")
        out.write_text(SVG.read_text().replace("#183650", "#1b3348"))
        self.submit(packet)
        after = self.next_round("recheck")
        self.assertEqual(before["candidate"], after["candidate"])
        self.assertNotEqual(before["revision"], after["revision"])
        self.assertEqual(len(after["tasks"]), 2)
        self.assertEqual(len(list((self.team / "history").glob("*/diagram.svg"))), 1)
        self.assertFalse(list((self.root / "recheck").rglob("history")))

    def test_missing_concept_routes_to_illustration(self):
        self.start()
        self.architecture(self.root / "one" / "architecture")
        self.next_round("two")
        packet = self.root / "two" / "illustration"
        (packet / "out/diagram.svg").write_text(
            SVG.read_text().replace('id="pair1"', 'id="lost"')
        )
        self.submit(packet)
        state = self.next_round("fix", rc=1)
        self.assertEqual(state["stage"], "illustration")
        result = self.root / "fix" / "illustration"
        self.assertIn("pair1", read(result / "task.json")["feedback"])
        self.assertFalse(list((result / "in").rglob("*.svg")))
        shutil.copyfile(SVG, result / "out/diagram.svg")
        self.submit(result)
        self.assertEqual(len(self.next_round("again")["tasks"]), 2)

    def test_partial_even_when_reviewers_return(self):
        root = self.draw(unknowns=["接口未核实"])
        self.submit(self.review_packet(root / "semantic"))
        self.submit(self.review_packet(root / "visual", "partial"))
        result = self.call("next", "--strict", rc=1)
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
        self.assertEqual(self.call("next", rc=1)["stage"], "review")

    def parse(self):
        if not shutil.which("verilator"):
            self.skipTest("缺少 Verilator")
        self.script(
            "hdl parse --backend verilator",
            "--top",
            "stages",
            "--snapshot-root",
            self.rtl,
            self.rtl,
            "-o",
            self.raw,
        )

    def test_bilingual_one_view_requires_both_drawings_and_reviews(self):
        self.start(lang=None)
        self.architecture(self.root / "one" / "architecture")
        self.next_round("two")
        packet = self.root / "two" / "illustration"
        folder = packet / "out/artwork"
        folder.mkdir(exist_ok=True)
        shutil.copyfile(SVG, folder / "diagram.en.svg")
        self.assertEqual(self.submit(packet, rc=1)["status"], "blocked")
        zh = (
            SVG.read_text()
            .replace("Input registers", "输入寄存器")
            .replace("Middle registers", "中间寄存器")
            .replace("Output registers", "输出寄存器")
        )
        (folder / "diagram.zh.svg").write_text(zh, encoding="utf-8")
        self.submit(packet)
        state = self.next_round("three")
        self.assertEqual(len(state["tasks"]), 2)

        def report(path, verdict="pass"):
            self.review_packet(path, verdict, "illustration")
            f = path / read(path / "task.json")["output"]
            put(f, dict(read(f), languages=["zh", "en"]))
            self.submit(path)

        # 漏核一种语言时只退回这一份报告。
        self.submit(self.review_packet(self.root / "three" / "semantic"))
        report(self.root / "three" / "visual", "revise")
        invalid = self.next_round("missing", rc=1)
        self.assertEqual(invalid["stage"], "review")
        self.assertEqual([task["role"] for task in invalid["tasks"]], ["semantic"])
        report(self.root / "missing" / "semantic")
        before = self.next_round("fix", rc=1)
        self.assertEqual(before["stage"], "illustration")
        # 只改中文也必须重新审查两份报告。
        task = self.root / "fix" / "illustration"
        out = task / "out/artwork"
        shutil.copytree(task / "in" / before["candidate"], out)
        (out / "diagram.zh.svg").write_text(
            zh.replace("中间寄存器", "中间级寄存器"), encoding="utf-8"
        )
        self.submit(task)
        after = self.next_round("again")
        self.assertNotEqual(before["revision"], after["revision"])
        self.assertEqual(len(after["tasks"]), 2)
        for role in ("semantic", "visual"):
            report(self.root / "again" / role)
        self.assertIn(self.call("next")["status"], ("ready", "partial"))

    def test_chinese_only_rejects_english_copy(self):
        self.start(lang="zh")
        self.architecture(self.root / "one" / "architecture")
        self.next_round("two")
        task = self.root / "two" / "illustration"
        shutil.copyfile(SVG, task / "out/diagram.svg")
        self.submit(task)
        result = self.call("next", rc=1)
        self.assertEqual(result["stage"], "illustration")
        self.assertIn("中文", result["error"])

    def test_disputed_inputs_require_reinitialization(self):
        self.parse()
        self.start(raw=True)
        self.architecture(self.root / "one" / "architecture")
        self.next_round("two")
        packet = self.root / "two" / "illustration"
        shutil.copyfile(SVG, packet / "out/diagram.svg")
        self.submit(packet)
        self.next_round("three")
        root = self.root / "three"
        self.submit(self.review_packet(root / "semantic", "revise", "inputs"))
        rejected = self.next_round("four", rc=1)
        self.assertEqual(rejected["stage"], "inputs")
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
            "hdl parse --backend verilator",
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
        self.start("--scope", "stages.second", raw=True)
        self.assertEqual(read(self.team / "request.json")["scope"], "stages.second")
        (src / "body.f").write_text("-f ../../forbidden.f\n")
        self.script(
            "hdl parse --backend verilator",
            "-f",
            self.rtl / "rtl.f",
            "--snapshot-root",
            self.rtl,
            rc=1,
        )
        self.assertEqual(self.call("next", rc=1)["status"], "blocked")

    def test_ir_is_bound_to_real_snapshot(self):
        self.parse()
        old = read(self.raw)
        put(self.raw, {k: v for k, v in old.items() if k != "snapshot"})
        self.assertEqual(self.start(raw=True, rc=1)["status"], "blocked")
        put(self.raw, dict(old, config={"defines": ["OTHER"], "incdirs": []}))
        self.assertEqual(self.start(raw=True, rc=1)["status"], "blocked")
        put(self.raw, old)
        (self.rtl / "stages.sv").write_bytes(STAGES.read_bytes() + b"\n")
        self.assertEqual(self.start(raw=True, rc=1)["status"], "blocked")
        self.assertFalse(self.team.exists())
        self.script(
            "hdl parse --backend verilator",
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
            "hdl parse --backend verilator",
            "--snapshot-root",
            self.rtl,
            self.rtl,
            "-o",
            self.rtl / "bad.json",
            rc=2,
        )
        self.assertFalse((self.rtl / "bad.json").exists())
