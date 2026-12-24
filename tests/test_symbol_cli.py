import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from cli_helpers import CommandCase, run, svg


class Commands(CommandCase):
    def test_catalog(self):
        r = run("scripts/cli.py", "visualization", "symbols", "--list")
        self.check(
            "symbols: 列出至少 40 个图元",
            r.returncode == 0 and len(r.stdout.splitlines()) >= 40,
            r.stdout[:80],
        )
        names = {line.split(" · ")[0] for line in r.stdout.splitlines()}
        self.check("位操作改用线注", names.isdisjoint({"Concat", "Slice", "Sign-Ext"}))
        self.check(
            "保留编解码器与左右移位器",
            {"Encoder", "Decoder", "Left Shift", "Right Shift"} <= names,
        )
        r = run(
            "scripts/cli.py", "visualization", "symbols",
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
        self.check(
            "symbols: 变换与 id",
            'id="m1"' in r.stdout and "translate(10 20) scale(2)" in r.stdout,
            r.stdout[:120],
        )
        r = run("scripts/cli.py", "visualization", "symbols", "no_such_symbol")
        self.check("symbols: 未知符号返回错误", r.returncode == 1)

    def test_aliases(self):
        for alias in ("dff", "reg", "register", "flop", "pe", "PE"):
            r = run("scripts/cli.py", "visualization", "symbols", alias, "--info")
            self.check(
                alias,
                r.returncode == 0
                and ("Register / D-FF" if alias.lower() != "pe" else "PE ·")
                in r.stdout,
                r.stderr,
            )
        for name, expected in [
            ("sync fifo", "(144,37)"),
            ("mux n:1", "10、30、50、70"),
        ]:
            self.check(
                name, expected in run("scripts/cli.py", "visualization", "symbols", name, "--info").stdout
            )

    def test_labels(self):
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
            group = ET.fromstring(run("scripts/cli.py", "visualization", "symbols", name).stdout)
            self.check(name + " 标签", [t.text for t in group.iter("text")] == labels)
        for symbol, labels, anchor in [
            ("Latch", ["D", "Q", "EN"], "(0,40)"),
            ("Pipeline Register", [], "(50,90)"),
            ("LUT", ["LUT"], "(116,39)"),
        ]:
            result = run("scripts/cli.py", "visualization", "symbols", symbol, "--info")
            group = ET.fromstring(result.stdout)
            self.check(
                symbol + " 标签与锚点",
                [t.text for t in group.iter("text")] == labels
                and anchor in result.stdout,
            )

    def test_compare(self):
        for mode, label in zip(("eq", "ne", "lt", "le", "gt", "ge"), "=≠<≤>≥"):
            cmp_svg = ET.fromstring(
                run("scripts/cli.py", "visualization", "symbols", "cmp", "--compare", mode).stdout
            )
            self.check(
                "比较器 " + mode,
                cmp_svg.find(".//text").text == label
                and cmp_svg.find(".//circle") is not None,
            )
        multi = ET.fromstring(
            run("scripts/cli.py", "visualization", "symbols", "cmp", "--compare", "multi").stdout
        )
        self.check(
            "比较器三路输出",
            multi.find(".//rect") is not None
            and [t.text for t in multi.iter("text")] == ["A > B", "A = B", "A < B"],
        )
        selectable = run("scripts/cli.py", "visualization", "symbols", "cmp", "--compare", "selectable").stdout
        self.check("比较器选择端", "M36 44 V48" in selectable and ">CMP<" in selectable)
        self.check(
            "其他图元拒绝比较条件",
            run("scripts/cli.py", "visualization", "symbols", "adder", "--compare", "eq").returncode != 0,
        )

    def test_mux(self):
        muxes = [
            line
            for line in run("scripts/cli.py", "visualization", "symbols", "--list").stdout.splitlines()
            if line.startswith("MUX")
        ]
        self.check("MUX 唯一条目", len(muxes) == 1)
        for n, alias in [(2, "mux 2:1"), (4, "mux n:1"), (8, None)]:
            mux = run("scripts/cli.py", "visualization", "symbols", "mux", "--inputs", str(n))
            self.check(
                f"MUX {n} 路输入",
                mux.stdout.count("H17") == n
                and (
                    not alias or mux.stdout == run("scripts/cli.py", "visualization", "symbols", alias).stdout
                ),
            )
        self.check(
            "MUX 拒绝单路输入",
            run("scripts/cli.py", "visualization", "symbols", "mux", "--inputs", "1").returncode != 0,
        )

    def test_shapes(self):
        sync = run("scripts/cli.py", "visualization", "symbols", "sync fifo").stdout
        async_fifo = run("scripts/cli.py", "visualization", "symbols", "async fifo").stdout
        self.check(
            "FIFO 仅标签不同",
            "Sync FIFO" in sync
            and sync.replace("Sync FIFO", "Async FIFO") == async_fifo,
        )
        left = run("scripts/cli.py", "visualization", "symbols", "left shift").stdout
        right = run("scripts/cli.py", "visualization", "symbols", "right shift").stdout
        self.check(
            "移位方向",
            "L26 24" in left
            and "L46 24" in right
            and run("scripts/cli.py", "visualization", "symbols", "shifter").stdout == left,
        )
        demux = run("scripts/cli.py", "visualization", "symbols", "demux").stdout
        self.check(
            "DEMUX 镜像双输出",
            "17,18 47,2 47,78 17,62" in demux and demux.count("H64") == 2,
        )
        four = run("scripts/cli.py", "visualization", "symbols", "demux", "--outputs", "4").stdout
        self.check(
            "DEMUX 四输出兼容旧名称",
            four.count("H64") == 4
            and four == run("scripts/cli.py", "visualization", "symbols", "demux 1:n").stdout,
        )
        self.check(
            "DEMUX 拒绝单路输出",
            run("scripts/cli.py", "visualization", "symbols", "demux", "--outputs", "1").returncode != 0,
        )
        xbar = run("scripts/cli.py", "visualization", "symbols", "xbar").stdout
        self.check(
            "Xbar 直通和交叉",
            xbar.count("<circle") == 4
            and "M23 20 H58 M23 44 H58 M23 20 L58 44 M23 44 L58 20" in xbar,
        )
        ff = ET.fromstring(run("scripts/cli.py", "visualization", "symbols", "dff").stdout).find(".//rect")
        self.check("D-FF 窄版", float(ff.get("width")) < float(ff.get("height")))

    def test_invalid(self):
        for flag, value in [
            ("--id", "a&b"),
            ("--scale", "nan"),
            ("--x", "inf"),
            ("--color", "url(x)"),
        ]:
            self.check(
                flag, run("scripts/cli.py", "visualization", "symbols", "adder", flag, value).returncode != 0
            )

    def test_compose(self):
        with tempfile.TemporaryDirectory() as directory:
            r = run(
                "scripts/cli.py", "visualization", "symbols", "adder", "--x", "50", "--y", "50", "--id", "add1"
            )
            sym = r.stdout
            self.check(
                "符号非空",
                r.returncode == 0
                and 'id="add1"' in sym
                and len(ET.fromstring(sym)) > 0,
            )
            tmp = Path(directory) / "_generated.svg"
            tmp.write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">'
                '<rect width="300" height="200" fill="#fff"/><g color="#2f5d8a">'
                + sym
                + "</g></svg>"
            )
            rc, out = svg(tmp, "--english-only")

            self.check("symbols: 拼装图通过 svg_check", rc == 0 and out["ok"], out)
