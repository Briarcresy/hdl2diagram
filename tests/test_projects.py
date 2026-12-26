"""可选的外部 RTL 回归。HDL2DIAGRAM_CASES 指向工程根目录，支持平铺或按 HDL 分组。"""

import os
from pathlib import Path
import shutil
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CASES = Path(os.environ.get("HDL2DIAGRAM_CASES", os.environ.get("RTL2DIAGRAM_CASES", ROOT.parent / "tests")))
sys.path.insert(0, str(ROOT / "scripts"))
from hdl2diagram.analysis.verilator import build_ir_raw  # noqa: E402


def project(folder, top, defines=()):
    for base in (CASES, CASES / "verilog", CASES / "systemverilog"):
        src = base / folder
        if src.is_dir():
            break
    else:
        raise unittest.SkipTest(f"在 {CASES} 下找不到外部工程 {folder}")
    if not shutil.which("verilator"):
        raise unittest.SkipTest(f"需要 Verilator 与外部工程 {src}")
    files = [str(src)]
    if folder == "aes128":
        files = [
            str(src / line)
            for line in (src / "files.f").read_text().splitlines()
            if line.strip()
        ]
    return build_ir_raw(files, top, defines=defines)


class ProjectTest(unittest.TestCase):
    def test_jyd(self):
        for trace in (False, True):
            raw = project("jyd", "myCPU", ["ENABLE_DEBUG_TRACE"] if trace else [])
            top = raw["modules"]["myCPU"]
            self.assertEqual(len(top["ports"]), 14 if trace else 9)
            instances = {i["instance_name"]: i for i in top["instances"]}
            self.assertEqual(len(instances), 17)
            self.assertEqual(
                instances["mem_mux_instance"]["orig_module_type"], "ex_mux"
            )
            pins = {
                (name, p["port"]): p for name, i in instances.items() for p in i["pins"]
            }
            self.assertEqual(len(pins), 162)
            self.assertEqual(
                {k for k, p in pins.items() if p["kind"] == "unconnected"},
                set() if trace else {("mem_wb", "mem_pc4"), ("mem_wb", "wb_pc4")},
            )
            self.assertEqual(pins["npc_inst", "pc_add_imm"]["op"], "ADD")
            scope = raw["scopes"]["myCPU"]
            self.assertEqual(
                {
                    (e["to"]["instance"], e["to"]["port"])
                    for e in scope["edges"]
                    if e["net"] == "ex_post_result"
                },
                {("npc_inst", "alu_result"), ("ex_mem", "ex_alu_result")},
            )
            self.assertFalse(
                any(
                    e["to"]["port"] in ("pc_add_imm", "pc_add_4")
                    for e in scope["edges"]
                )
            )
            assigns = {a["lhs"]: a for a in scope["assigns"]}
            self.assertEqual(assigns["pcadd4"]["op"], "ADD")
            self.assertEqual(assigns["ex_post_rs2v"]["kind"], "comb")

    def test_crossbar(self):
        raw = project("axi_crossbar", "axi_crossbar")
        top = raw["modules"]["axi_crossbar"]
        self.assertEqual(len(top["instances"]), 2)
        for i in top["instances"]:
            sub = raw["modules"][i["module_type"]]
            paths = [si["instance_name"] for si in sub["instances"]]
            self.assertEqual(len(paths), 20)
            self.assertEqual(len(set(paths)), 20)
            self.assertIn("s_ifaces[0].addr_inst", paths)
            self.assertIn("m_ifaces[3].reg_inst", paths)


if __name__ == "__main__":
    unittest.main()
