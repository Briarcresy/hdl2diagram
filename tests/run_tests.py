#!/usr/bin/env python3
"""rtl2diagram 脚本回归测试。在技能根目录运行：python3 tests/run_tests.py"""

import json
import os
import shutil
import tempfile
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
PY = sys.executable
results = []


def run(*args):
    return subprocess.run(
        [PY, *map(str, args)], capture_output=True, text=True, cwd=ROOT
    )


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
for key in (
    "xmlns",
    "<filter>",
    "<foreignObject>",
    "filter 属性",
    "#missing",
    "纯白背景",
):
    check(f"svg_check: 报出 {key}", key in text, text)
check("svg_check: 坏 SVG 返回非零", rc != 0)

rc, out = svg("bad_ratio_cjk.svg", "--english-only")
text = " ".join(out["errors"])
check("svg_check: 宽高比例不符", "比例不一致" in text, text)
check("svg_check: CJK 文字", "CJK" in text, text)

rc, out = svg("bad_hard_rules.svg", "--warn-instance-names")
check("svg_check: 实例名警告", any("u_core_inst" in w for w in out["warnings"]), out)

if shutil.which("verilator"):
    # parse_verilog
    r = run("scripts/parse_verilog.py", "--brief", "--format", "md", FIX / "pkg_order")
    check(
        "parse_verilog: package 文件自动排前",
        r.returncode == 0 and "a_user" in r.stdout,
        r.stderr,
    )

    r = run("scripts/parse_verilog.py", "--brief", FIX / "macro_top.sv")
    check(
        "parse_verilog: 缺宏时给出提示与原始报错",
        r.returncode == 1 and "-D" in r.stderr and "%Error" in r.stderr,
        r.stderr,
    )

    with tempfile.TemporaryDirectory() as directory:
        d = Path(directory)

        def parse(*args):
            return run("scripts/parse_verilog.py", "--brief", "--format", "md", *args)

        a, b, t = d / "config a.sv", d / "b.sv", d / "t.sv"
        a.write_text("`define W 8\n")
        b.write_text(
            "package pkg;\n`ifdef W\nparameter W=8;\n`else\nparameter W=4;\n`endif\nendpackage\n"
        )
        t.write_text("module t(input [pkg::W-1:0] x); endmodule\n")
        for path in [t]:
            before = path.read_bytes()
            r = parse(a,b,t,"-o",path)
            check(
                "保护 " + path.name,
                r.returncode != 0 and path.read_bytes() == before,
                r.stderr,
            )
        t.write_text(
            "interface bus; logic a; endinterface module t #(parameter W=8)(input logic [3:0][W-1:0] x); bus b(); endmodule"
        )
        r = parse(t)
        check(
            "打包数组位宽",
            "x[32]" in r.stdout,
            r.stderr,
        )
        t.write_text("module t(input a); endmodule")
        b.write_text("module t(input [7:0] a); endmodule")
        r = parse(t, b)
        check("重复定义警告", "MODDUP" in r.stdout, r.stderr)
        check("顶层错误", "无法找到顶层" in parse("--top", "missing", t).stderr)
else:
    print("SKIP 未安装 Verilator，跳过 RTL 集成测试")
with tempfile.TemporaryDirectory() as directory:
    tmp = Path(directory) / "_generated.svg"
    def verify(content):
        tmp.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
            + content
            + "</svg>"
        )
        return svg(tmp, "--strict")[0] == 0

    rect = '<rect width="100%" height="100%" fill="white"/>'
    check(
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
        check(css, verify(f"<style>{css}</style><g>{plate}</g>") == expected)
    for inline, expected in [
        ("fill:white", False),
        ("fill:white !IMPORTANT", True),
        ("fill:white !important; /* opacity */ opacity:0", False),
    ]:
        styled = plate.replace("<rect ", f'<rect style="{inline}" ')
        check(inline, verify("<style>.bg{fill:black !important}</style>" + styled) == expected)
    for attr in [
        'opacity="0"',
        'display="none"',
        'transform="translate(70)"',
        'visibility="hidden"',
        'fill-opacity=".4"',
    ]:
        check(attr, not verify(f"<g {attr}>{rect}</g>"))
    for tag in [
        "<style>circle{filter:blur(2px)}</style>",
        '<div xmlns="http://www.w3.org/1999/xhtml"/>',
    ]:
        check(tag, not verify(rect + tag))
    r = subprocess.run(
        [
            PY,
            "scripts/svg_check.py",
            "--svg",
            FIX / "good.svg",
            "--strict",
            "--bbox-check",
        ],
        cwd=ROOT,
        capture_output=True,
        env={**os.environ, "PATH": ""},
    )
    check(
        "严格模式不能跳过边界检查",
        r.returncode != 0 and json.loads(r.stdout)["checks_skipped"] == ["bbox"],
    )
    if shutil.which("inkscape"):
        rc, report = svg("good.svg", "--bbox-check", "--strict")
        check("合规图严格边界检查", rc == 0, report)
    if shutil.which("inkscape") or shutil.which("rsvg-convert"):
        dest = tmp.with_suffix(".png")
        dest.write_bytes(b"original")

        def export(*args):
            return run(
                "scripts/export_png.py",
                "--svg",
                FIX / "good.svg",
                "-o",
                dest,
                *args,
            )

        r = export("--crop", "0,0,10000,10000")
        check(
            "裁剪失败保留原图",
            r.returncode != 0 and dest.read_bytes() == b"original",
            r.stderr,
        )
    else:
        print("SKIP 缺少 PNG 渲染工具")

print(f"\n{sum(results)}/{len(results)} 通过")
raise SystemExit(0 if all(results) else 1)
