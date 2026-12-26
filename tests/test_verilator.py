import unittest
import json
import shutil
import tempfile
from pathlib import Path

from cli_helpers import CommandCase, run, FIX


class Commands(CommandCase):
    @unittest.skipUnless(shutil.which("verilator"), "缺少所需外部工具")
    def test_interfaces(self):
        r = run("scripts/cli.py", "hdl", "parse", "--backend", "verilator", "--brief", FIX / "interfaces.sv")
        data = json.loads(r.stdout)
        links = data["interface_bindings"]["top"]
        self.check(
            "数组接口独立绑定",
            len(links["link[0]"]) == 1 and len(links["link[1]"]) == 2,
        )
        self.check(
            "modport 请求和响应方向",
            {
                (e["from"], e["to"], tuple(e["examples"]))
                for e in data["connections_summary"]["top"]
            }
            == {("src", "dst", ("link[1].req",)), ("dst", "src", ("link[1].ack",))},
        )
        self.check("接口边界转发", len(data["connections_summary"]["dst"]) == 2)
        self.check(
            "未声明角色保留诊断",
            not links["unknown"][0]["complete"]
            and any("未完全确认" in w for w in data["parse_warnings"]),
        )
        r = run(
            "scripts/cli.py", "hdl", "parse", "--backend", "verilator",
            "--brief",
            "--format",
            "md",
            FIX / "interfaces.sv",
        )
        self.check(
            "接口摘要区分单端与未知方向",
            "仅见一个实例端点" in r.stdout and "端口连接未完全确认" in r.stdout,
        )

    @unittest.skipUnless(shutil.which("verilator"), "缺少所需外部工具")
    def test_flags(self):
        r = run(
            "scripts/cli.py", "hdl", "parse", "--backend", "verilator", "--brief", "--format", "md", FIX / "pkg_order"
        )
        self.check(
            "parse_verilog: package 文件自动排前",
            r.returncode == 0 and "a_user" in r.stdout,
            r.stderr,
        )

        r = run("scripts/cli.py", "hdl", "parse", "--backend", "verilator", "--brief", FIX / "macro_top.sv")
        self.check(
            "parse_verilog: 缺宏时给出提示与原始报错",
            r.returncode == 1 and "-D" in r.stderr and "%Error" in r.stderr,
            r.stderr,
        )

        r = run("scripts/cli.py", "hdl", "parse", "--backend", "verilator", "--brief", "-f", FIX / "macro.f")
        self.check(
            "parse_verilog: -f 文件列表带宏",
            r.returncode == 0 and "macro_top" in r.stdout,
            r.stderr,
        )

        r = run("scripts/cli.py", "hdl", "parse", "--backend", "verilator", "--brief", FIX / "two_tops.v")
        self.check(
            "parse_verilog: 多顶层列出子实例数",
            r.returncode == 1 and "top_a" in r.stderr and "子实例" in r.stderr,
            r.stderr,
        )

        r = run(
            "scripts/cli.py", "hdl", "parse", "--backend", "verilator", "--brief", "--top", "top_a", FIX / "two_tops.v"
        )
        self.check("parse_verilog: --top 生效", r.returncode == 0, r.stderr)

    @unittest.skipUnless(shutil.which("verilator"), "缺少所需外部工具")
    def test_files(self):
        with tempfile.TemporaryDirectory() as directory:
            d = Path(directory)

            def parse(*args):
                return run(
                    "scripts/cli.py", "hdl", "parse", "--backend", "verilator", "--brief", "--format", "md", *args
                )

            a, b, t = d / "config a.sv", d / "b.sv", d / "t.sv"
            a.write_text("`define W 8\n")
            b.write_text(
                "package pkg;\n`ifdef W\nparameter W=8;\n`else\nparameter W=4;\n`endif\nendpackage\n"
            )
            t.write_text("module t(input [pkg::W-1:0] x); endmodule\n")
            fl = d / "defs.f"
            fl.write_text('"config a.sv"\n')
            nested = d / "list.f"
            nested.write_text("-f defs.f b.sv t.sv\n")
            for label, inputs in [
                ("显式顺序", [a, b, t]),
                ("混合顺序", ["-f", fl, b, t]),
                ("嵌套列表", ["-f", nested]),
            ]:
                r = parse(*inputs)
                self.check(label, r.returncode == 0 and "x[8]" in r.stdout, r.stderr)
            for path in [t, fl]:
                before = path.read_bytes()
                r = parse("-f", nested, "-o", path)
                self.check(
                    "保护 " + path.name,
                    r.returncode != 0 and path.read_bytes() == before,
                    r.stderr,
                )
            fl.write_text(f"-I . -D WIDTH=4 {FIX / 'macro_top.sv'}")
            r = parse("-f", fl)
            self.check("分离参数", "d[4]" in r.stdout, r.stderr)
            for option in ["-y lib", "-f defs.f"]:
                fl.write_text(option)
                r = parse("-f", fl)
                self.check(
                    "列表诊断 " + option,
                    r.returncode == 1 and "defs.f:1" in r.stderr,
                    r.stderr,
                )
            t.write_text(
                "interface bus; logic a; endinterface module t #(parameter W=8)(input logic [3:0][W-1:0] x); bus b(); endmodule"
            )
            r = parse(t)
            self.check(
                "打包数组、参数与接口",
                all(k in r.stdout for k in ["x[32]", "W=", "接口 bus ×1"])
                and "子模块 bus" not in r.stdout,
                r.stderr,
            )
            t.write_text("module t(input a); endmodule")
            b.write_text("module t(input [7:0] a); endmodule")
            r = parse(t, b)
            self.check("重复定义警告", "MODDUP" in r.stdout, r.stderr)
            self.check(
                "顶层错误", "无法找到顶层" in parse("--top", "missing", t).stderr
            )

    def test_missing_input(self):
        self.check("无输入诊断", "至少一个" in run("scripts/cli.py", "hdl", "parse", "--backend", "verilator").stderr)

    @unittest.skipUnless(shutil.which("verilator"), "缺少 Verilator")
    def test_explicit_and_auto_verilator(self):
        with tempfile.TemporaryDirectory() as directory:
            results = []
            for script in ("hdl parse --backend verilator", "hdl parse"):
                path = Path(directory) / (script + ".json")
                result = run("scripts/cli.py", *script.split(), "-f", FIX / "macro.f", "-o", path)
                self.assertEqual(result.returncode, 0, result.stderr)
                results.append(json.loads(path.read_text(encoding="utf-8")))
            explicit, unified = results
            for key, value in explicit.items():
                if key == "parser":
                    for field, expected in value.items():
                        self.assertEqual(expected, unified[key][field])
                else:
                    self.assertEqual(value, unified[key], key)
