#!/usr/bin/env python3
"""rtl2diagram 脚本回归测试。在技能根目录运行：python3 tests/run_tests.py"""

import json
import os
import shutil
import tempfile
import struct
import xml.etree.ElementTree as ET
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
    r = run("scripts/parse_verilog.py", "--brief", FIX / "interfaces.sv")
    data = json.loads(r.stdout)
    links = data["interface_bindings"]["top"]
    check("数组接口独立绑定", len(links["link[0]"]) == 1 and len(links["link[1]"]) == 2)
    check(
        "modport 请求和响应方向",
        {
            (e["from"], e["to"], tuple(e["examples"]))
            for e in data["connections_summary"]["top"]
        }
        == {("src", "dst", ("link[1].req",)), ("dst", "src", ("link[1].ack",))},
    )
    check("接口边界转发", len(data["connections_summary"]["dst"]) == 2)
    check(
        "未声明角色保留诊断",
        not links["unknown"][0]["complete"]
        and any("未完全确认" in w for w in data["parse_warnings"]),
    )
    r = run(
        "scripts/parse_verilog.py", "--brief", "--format", "md", FIX / "interfaces.sv"
    )
    check(
        "接口摘要区分单端与未知方向",
        "仅见一个实例端点" in r.stdout and "端口连接未完全确认" in r.stdout,
    )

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

    r = run("scripts/parse_verilog.py", "--brief", "-f", FIX / "macro.f")
    check(
        "parse_verilog: -f 文件列表带宏",
        r.returncode == 0 and "macro_top" in r.stdout,
        r.stderr,
    )

    r = run("scripts/parse_verilog.py", "--brief", FIX / "two_tops.v")
    check(
        "parse_verilog: 多顶层列出子实例数",
        r.returncode == 1 and "top_a" in r.stderr and "子实例" in r.stderr,
        r.stderr,
    )

    r = run("scripts/parse_verilog.py", "--brief", "--top", "top_a", FIX / "two_tops.v")
    check("parse_verilog: --top 生效", r.returncode == 0, r.stderr)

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
            check(label, r.returncode == 0 and "x[8]" in r.stdout, r.stderr)
        for path in [t, fl]:
            before = path.read_bytes()
            r = parse("-f", nested, "-o", path)
            check(
                "保护 " + path.name,
                r.returncode != 0 and path.read_bytes() == before,
                r.stderr,
            )
        fl.write_text(f"-I . -D WIDTH=4 {FIX / 'macro_top.sv'}")
        r = parse("-f", fl)
        check("分离参数", "d[4]" in r.stdout, r.stderr)
        for option in ["-y lib", "-f defs.f"]:
            fl.write_text(option)
            r = parse("-f", fl)
            check(
                "列表诊断 " + option,
                r.returncode == 1 and "defs.f:1" in r.stderr,
                r.stderr,
            )
        t.write_text(
            "interface bus; logic a; endinterface module t #(parameter W=8)(input logic [3:0][W-1:0] x); bus b(); endmodule"
        )
        r = parse(t)
        check(
            "打包数组、参数与接口",
            all(k in r.stdout for k in ["x[32]", "W=", "接口 bus ×1"])
            and "子模块 bus" not in r.stdout,
            r.stderr,
        )
        t.write_text("module t(input a); endmodule")
        b.write_text("module t(input [7:0] a); endmodule")
        r = parse(t, b)
        check("重复定义警告", "MODDUP" in r.stdout, r.stderr)
        check("顶层错误", "无法找到顶层" in parse("--top", "missing", t).stderr)
else:
    print("SKIP 未安装 Verilator，跳过 RTL 集成测试")
check("无输入诊断", "至少一个" in run("scripts/parse_verilog.py").stderr)

# symbols
r = run("scripts/symbols.py", "--list")
check(
    "symbols: 列出至少 40 个图元",
    r.returncode == 0 and len(r.stdout.splitlines()) >= 40,
    r.stdout[:80],
)
names = {line.split(" · ")[0] for line in r.stdout.splitlines()}
check("位操作改用线注", names.isdisjoint({"Concat", "Slice", "Sign-Ext"}))
check("保留编解码器与左右移位器", {"Encoder", "Decoder", "Left Shift", "Right Shift"} <= names)
r = run(
    "scripts/symbols.py",
    "mux 2",
    "--x",
    "10",
    "--y",
    "20",
    "--scale",
    "2",
    "--id",
    "m1",
)
check(
    "symbols: 变换与 id",
    'id="m1"' in r.stdout and "translate(10 20) scale(2)" in r.stdout,
    r.stdout[:120],
)
r = run("scripts/symbols.py", "no_such_symbol")
check("symbols: 未知符号返回错误", r.returncode == 1)

# 用 symbols 输出拼成完整 SVG，应能通过检查
for alias in ("dff", "reg", "register", "flop", "pe", "PE"):
    r = run("scripts/symbols.py", alias, "--info")
    check(
        alias,
        r.returncode == 0
        and ("Register / D-FF" if alias.lower() != "pe" else "PE ·") in r.stdout,
        r.stderr,
    )
for name, expected in [("sync fifo", "(144,37)"), ("mux n:1", "10、30、50、70")]:
    check(name, expected in run("scripts/symbols.py", name, "--info").stdout)
for name, labels in [
    ("mux", []),
    ("mux n:1", []),
    ("demux", []),
    ("encoder", ["Encoder"]),
    ("decoder", ["Decoder"]),
    ("arbiter", ["Arbiter"]),
    ("regfile", ["Reg File"]),
    ("cache", ["Cache"]),
    ("counter", ["Counter"]),
    ("mac", ["MAC"]),
    ("alu", ["ALU"]),
]:
    group = ET.fromstring(run("scripts/symbols.py", name).stdout)
    check(name + " 标签", [t.text for t in group.iter("text")] == labels)
for symbol, labels, anchor in [
    ("Latch", ["D", "Q", "EN"], "(0,40)"),
    ("Pipeline Register", [], "(50,90)"),
    ("LUT", ["LUT"], "(116,39)"),
]:
    result = run("scripts/symbols.py", symbol, "--info")
    group = ET.fromstring(result.stdout)
    check(symbol + " 标签与锚点", [t.text for t in group.iter("text")] == labels and anchor in result.stdout)
for mode, label in zip(("eq", "ne", "lt", "le", "gt", "ge"), "=≠<≤>≥"):
    cmp_svg = ET.fromstring(run("scripts/symbols.py", "cmp", "--compare", mode).stdout)
    check("比较器 " + mode, cmp_svg.find(".//text").text == label and cmp_svg.find(".//circle") is not None)
multi = ET.fromstring(run("scripts/symbols.py", "cmp", "--compare", "multi").stdout)
check("比较器三路输出", multi.find(".//rect") is not None and
      [t.text for t in multi.iter("text")] == ["A > B", "A = B", "A < B"])
selectable = run("scripts/symbols.py", "cmp", "--compare", "selectable").stdout
check("比较器选择端", "M36 44 V48" in selectable and ">CMP<" in selectable)
check("其他图元拒绝比较条件", run("scripts/symbols.py", "adder", "--compare", "eq").returncode != 0)
muxes = [
    line
    for line in run("scripts/symbols.py", "--list").stdout.splitlines()
    if line.startswith("MUX")
]
check("MUX 唯一条目", len(muxes) == 1)
for n, alias in [(2, "mux 2:1"), (4, "mux n:1"), (8, None)]:
    mux = run("scripts/symbols.py", "mux", "--inputs", str(n))
    check(
        f"MUX {n} 路输入",
        mux.stdout.count("H17") == n
        and (not alias or mux.stdout == run("scripts/symbols.py", alias).stdout),
    )
check(
    "MUX 拒绝单路输入",
    run("scripts/symbols.py", "mux", "--inputs", "1").returncode != 0,
)
sync = run("scripts/symbols.py", "sync fifo").stdout
async_fifo = run("scripts/symbols.py", "async fifo").stdout
check(
    "FIFO 仅标签不同",
    "Sync FIFO" in sync and sync.replace("Sync FIFO", "Async FIFO") == async_fifo,
)
left = run("scripts/symbols.py", "left shift").stdout
right = run("scripts/symbols.py", "right shift").stdout
check(
    "移位方向",
    "L26 24" in left
    and "L46 24" in right
    and run("scripts/symbols.py", "shifter").stdout == left,
)
demux = run("scripts/symbols.py", "demux").stdout
check("DEMUX 镜像双输出", "17,18 47,2 47,78 17,62" in demux and demux.count("H64") == 2)
four = run("scripts/symbols.py", "demux", "--outputs", "4").stdout
check(
    "DEMUX 四输出兼容旧名称",
    four.count("H64") == 4 and four == run("scripts/symbols.py", "demux 1:n").stdout,
)
check(
    "DEMUX 拒绝单路输出",
    run("scripts/symbols.py", "demux", "--outputs", "1").returncode != 0,
)
xbar = run("scripts/symbols.py", "xbar").stdout
check(
    "Xbar 直通和交叉",
    xbar.count("<circle") == 4
    and "M23 20 H58 M23 44 H58 M23 20 L58 44 M23 44 L58 20" in xbar,
)
ff = ET.fromstring(run("scripts/symbols.py", "dff").stdout).find(".//rect")
check("D-FF 窄版", float(ff.get("width")) < float(ff.get("height")))
for flag, value in [
    ("--id", "a&b"),
    ("--scale", "nan"),
    ("--x", "inf"),
    ("--color", "url(x)"),
]:
    check(flag, run("scripts/symbols.py", "adder", flag, value).returncode != 0)
with tempfile.TemporaryDirectory() as directory:
    r = run("scripts/symbols.py", "adder", "--x", "50", "--y", "50", "--id", "add1")
    sym = r.stdout
    check(
        "符号非空",
        r.returncode == 0 and 'id="add1"' in sym and len(ET.fromstring(sym)) > 0,
    )
    tmp = Path(directory) / "_generated.svg"
    tmp.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">'
        '<rect width="300" height="200" fill="#fff"/><g color="#2f5d8a">'
        + sym
        + "</g></svg>"
    )
    rc, out = svg(tmp, "--english-only")

    check("symbols: 拼装图通过 svg_check", rc == 0 and out["ok"], out)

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
        verify(
            rect
            + '<rect id="box" width="10" height="10"/><text data-box="box" x="20" y="50" font-size="16">Test</text><line x1="0" x2="99" y1="45" y2="45" stroke="black"/>'
        )
        rc, report = svg(tmp, "--bbox-check", "--strict")
        check(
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
            check(
                "几何检查正常执行",
                not report["errors"] and not report["checks_skipped"],
                report,
            )
            return " ".join(report["warnings"])

        boxes = '<rect id="src" data-role="module" y="40" width="10" height="20"/><rect id="dst" data-role="module" x="80" y="40" width="20" height="20"/>'

        def path(d):
            return f'<g transform="translate(10 10)"><g transform="scale(2)"><path id="wire" data-from="src" data-to="dst" d="{d}" stroke="black" fill="none"/></g></g>'

        check(
            "相对折线与嵌套变换贴边",
            not routes(boxes + path("m0 20 h10 v-5 H25 l0 5 10 0")),
        )
        check("箭头悬空", "悬空" in routes(boxes + path("M0 20 L30 20")))
        check("箭头伸入", "伸入框内" in routes(boxes + path("M0 20 H40")))
        check(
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
        check("折线路径压字", "穿过文字" in routes(path("M0 20 H35") + label))
        check("底板在连线下方仍压字", "穿过文字" in routes(plate + poly + label))
        check("底板遮挡连线", not routes(poly + plate + label))
        group = '<rect x="10" y="20" width="30" height="20" data-row="pe" data-size="cell"/>'
        check(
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
        check("同组矩形偏差", "未对齐" in issues and "尺寸不一致" in issues)
        check(
            "同列偏差",
            "左边未对齐"
            in routes(
                group.replace("data-row", "data-col")
                + group.replace("data-row", "data-col").replace('x="10"', 'x="13"')
            ),
        )
        check("原路折返", "折返" in routes(boxes + path("M0 20 H20 h-10 H35")))
        panel = '<rect id="panel" width="90" height="90" fill="#fff"/><text x="12" y="44" fill="#aaa" data-box="panel">PE</text>'
        check("低对比度", "对比度" in routes(panel))
        check("深色文字", "对比度" not in routes(panel.replace("#aaa", "#123456")))
        check(
            "显式样式覆盖时跳过估算",
            "对比度" not in routes("<style>text{fill:black}</style>" + panel),
        )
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
                "--width",
                "1000",
                *args,
            )

        r = export("--crop", "0,0,10000,10000")
        check(
            "裁剪失败保留原图",
            r.returncode != 0 and dest.read_bytes() == b"original",
            r.stderr,
        )
        r = export()
        check(
            "栏宽预览",
            r.returncode == 0
            and struct.unpack(">II", dest.read_bytes()[16:24]) == (1000, 750),
            r.stderr,
        )
    else:
        print("SKIP 缺少 PNG 渲染工具")

with tempfile.TemporaryDirectory() as directory:
    folder = Path(directory)
    scores = folder / "scores.csv"
    header = "图,语义,抽象,连接,构图,可读性,出版质量,重大错误,依据\n"
    scores.write_text(
        header + "A,4,4,4,4,4,4,否,已核对\nB,0,4,4,4,4,4,是,配置错误\n",
        encoding="utf-8",
    )
    result = run("tests/quality.py", "score", scores)
    grades = json.loads(result.stdout)
    check(
        "权重及重大错误独立记录",
        grades["A"]["加权分"] == 100
        and grades["B"]["加权分"] == 70
        and grades["B"]["需修正后复评"],
    )
    scores.write_text(
        header + "A,5,4,4,4,4,4,否,越界\nB,1,1,1,1,1,1,否,测试\n", encoding="utf-8"
    )
    check("拒绝越界评分", run("tests/quality.py", "score", scores).returncode != 0)
    if shutil.which("inkscape"):
        pair = folder / "blind"
        result = run(
            "tests/quality.py", "pair", FIX / "good.svg", FIX / "good.svg", pair
        )
        check(
            "评审文件与版本映射分开",
            result.returncode == 0
            and {f.name for f in (pair / "review").iterdir()}
            == {"A.png", "B.png", "scores.csv"}
            and (pair / "key.json").exists(),
            result.stderr,
        )
        check(
            "禁止覆盖已有评审目录",
            run(
                "tests/quality.py", "pair", FIX / "good.svg", FIX / "good.svg", pair
            ).returncode
            != 0,
        )
        result = run(
            "tests/quality.py", "audit", FIX / "bad_hard_rules.svg", FIX / "good.svg"
        )
        audit = json.loads(result.stdout)
        check(
            "批量审图保留失败与成功记录",
            result.returncode == 1 and audit[0]["errors"] and audit[1]["ok"],
        )

print(f"\n{sum(results)}/{len(results)} 通过")
# 将同一入口用于解析、设计视图与实际出图。缺少外部工程时由 unittest 列出跳过项。
print("开始运行解析、双模式绘图与协作专项测试", flush=True)
suite = subprocess.run(
    [PY, "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT
)
raise SystemExit(0 if all(results) and suite.returncode == 0 else 1)
