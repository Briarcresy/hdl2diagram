#!/usr/bin/env python3
"""rtl2diagram 脚本回归测试。在技能根目录运行：python3 tests/run_tests.py"""

import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
PY = sys.executable
results = []


def run(*args):
    return subprocess.run([PY, *map(str, args)], capture_output=True, text=True, cwd=ROOT)


def check(name, cond, detail=""):
    results.append(cond)
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f"  -> {detail}"))


def svg(name, *flags):
    r = run("scripts/svg_check.py", "--svg", FIX / name, *flags)
    return r.returncode, json.loads(r.stdout)


rc, out = svg("good.svg", "--english-only", "--warn-instance-names")
check("svg_check: 合规 SVG 通过", rc == 0 and out["ok"], out)

rc, out = svg("bad_hard_rules.svg")
text = " ".join(out["errors"])
for key in ("xmlns", "<filter>", "<foreignObject>", "filter 属性", "#missing", "纯白背景"):
    check(f"svg_check: 报出 {key}", key in text, text)
check("svg_check: 坏 SVG 返回非零", rc != 0)

rc, out = svg("bad_ratio_cjk.svg", "--english-only")
text = " ".join(out["errors"])
check("svg_check: 宽高比例不符", "比例不一致" in text, text)
check("svg_check: CJK 文字", "CJK" in text, text)

rc, out = svg("bad_hard_rules.svg", "--warn-instance-names")
check("svg_check: 实例名警告", any("u_core_inst" in w for w in out["warnings"]), out)

# parse_verilog
r = run("scripts/parse_verilog.py", "--brief", "--format", "md", FIX / "pkg_order")
check("parse_verilog: package 文件自动排前", r.returncode == 0 and "a_user" in r.stdout, r.stderr)

r = run("scripts/parse_verilog.py", "--brief", FIX / "macro_top.sv")
check("parse_verilog: 缺宏时给出提示与原始报错", r.returncode == 1 and "-D" in r.stderr and "%Error" in r.stderr, r.stderr)

r = run("scripts/parse_verilog.py", "--brief", "-f", FIX / "macro.f")
check("parse_verilog: -f 文件列表带宏", r.returncode == 0 and "macro_top" in r.stdout, r.stderr)

r = run("scripts/parse_verilog.py", "--brief", FIX / "two_tops.v")
check("parse_verilog: 多顶层列出子实例数", r.returncode == 1 and "top_a" in r.stderr and "子实例" in r.stderr, r.stderr)

r = run("scripts/parse_verilog.py", "--brief", "--top", "top_a", FIX / "two_tops.v")
check("parse_verilog: --top 生效", r.returncode == 0, r.stderr)

# symbols
r = run("scripts/symbols.py", "--list")
check("symbols: 列出 40+ 符号", r.returncode == 0 and len(r.stdout.splitlines()) >= 40, r.stdout[:80])
r = run("scripts/symbols.py", "mux 2", "--x", "10", "--y", "20", "--scale", "2", "--id", "m1")
check("symbols: 变换与 id", 'id="m1"' in r.stdout and "translate(10 20) scale(2)" in r.stdout, r.stdout[:120])
r = run("scripts/symbols.py", "no_such_symbol")
check("symbols: 未知符号返回错误", r.returncode == 1)

# 用 symbols 输出拼成完整 SVG，应能通过检查
sym = run("scripts/symbols.py", "adder", "--x", "50", "--y", "50", "--id", "add1").stdout
tmp = FIX / "_generated.svg"
tmp.write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">'
    '<rect width="300" height="200" fill="#fff"/><g color="#2f5d8a">' + sym + "</g></svg>"
)
rc, out = svg("_generated.svg", "--english-only")
tmp.unlink()
check("symbols: 拼装图通过 svg_check", rc == 0 and out["ok"], out)

print(f"\n{sum(results)}/{len(results)} 通过")
raise SystemExit(0 if all(results) else 1)
