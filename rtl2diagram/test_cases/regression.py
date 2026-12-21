"""在临时目录执行端到端回归、几何检查和篡改测试。"""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

CASES = Path(__file__).resolve().parent
SCRIPTS = CASES.parent / "scripts"
TINY = CASES / "open_source" / "tinyriscv"
NS = "{http://www.w3.org/2000/svg}"


def run(folder, name, args, code=0):
    result = subprocess.run(
        [sys.executable, SCRIPTS / (name + ".py"), *args], cwd=folder, text=True, capture_output=True
    )
    if result.returncode != code or (not code and result.stderr):
        raise RuntimeError(
            f"{name} 预期退出 {code}，实际退出 {result.returncode}。{result.stdout}{result.stderr}"
        )
    return result.stderr


def geometry(svg):
    """只检查业务路径，排除箭头、位宽斜杠、交叉留白和放大视锥。"""
    assert svg.isascii()
    root = ET.fromstring(svg)
    for panel in root.findall(NS + "g"):
        if not panel.get("id", "").startswith("panel_"):
            continue
        boxes = []
        tracks = set()
        for group in panel.findall(NS + "g"):
            if group.get("id", "").startswith("node__"):
                rect = group.find(NS + "rect")
                if rect is not None:
                    x, y, w, h = [float(rect.get(k)) for k in ("x", "y", "width", "height")]
                    boxes.append((x, y, x + w, y + h))
        for group in panel.findall(NS + "g"):
            if not group.get("id", "").startswith("edge__"):
                continue
            paths = [p for p in group.findall(NS + "path") if p.get("class") != "crossing-gap"]
            assert len(paths) == 1
            points = [(int(x), int(y)) for x, y in re.findall(r"(\d+),(\d+)", paths[0].get("d"))]
            assert len(points) >= 2
            for (x, y), (u, v) in zip(points, points[1:]):
                assert (x == u) != (y == v), group.get("id")
                for lft, top, right, bottom in boxes:
                    assert not (
                        max(x, u) > lft and min(x, u) < right and max(y, v) > top and min(y, v) < bottom
                    ), group.get("id")
                start, end = sorted((x, u) if y == v else (y, v))
                for n in range(start, end, 10):
                    key = (y == v, y if y == v else x, n)
                    assert key not in tracks, group.get("id")
                    tracks.add(key)


def check(folder, name, counts, annotations=None):
    raw = folder / "ir_raw.json"
    svg = folder / "arch.svg"
    mapping = folder / "diagram_map.json"
    args = ["--raw", raw, "--map", mapping]
    if annotations:
        args += ["--annotations", annotations]
    source = json.loads(raw.read_text())
    assert {s: len(data["edges"]) for s, data in source["scopes"].items()} == counts
    assert not source["parse_warnings"]
    run(folder, "render_diagram", [*args, "-o", svg])
    run(folder, "verify_diagram", [*args, "--svg", svg])
    geometry(svg.read_text())
    print(f"{name} 解析、渲染、校验、正交避障和英文检查通过。")


def tamper(folder):
    files = ["ir_raw.json", "diagram_map.json", "arch.svg", "ir_annotations.json"]
    original = [(folder / f).read_text() for f in files]
    raw, mapping, svg, ann = [json.loads(s) if f.endswith(".json") else s for s, f in zip(original, files)]
    args = [
        v
        for option, file in zip(["--raw", "--map", "--svg", "--annotations"], files)
        for v in (option, file)
    ]

    def reject(label, index, value, expected_error=None):
        path = folder / files[index]
        path.write_text(value if isinstance(value, str) else json.dumps(value))
        message = run(folder, "verify_diagram", args, 1)
        if expected_error and expected_error not in message:
            raise RuntimeError(f"{label} 未触发预期错误，实际输出为 {message}")
        path.write_text(original[index])
        print(f"已拒绝{label}，退出码 1。")

    migrated = deepcopy(raw)
    migrated["parser"]["version"] = "Verilator 0.000"
    migrated["source_files"] = ["/other/project/top.v"]
    migrated["parse_warnings"] = ["模拟环境元信息变化"]
    (folder / files[0]).write_text(json.dumps(migrated))
    run(folder, "verify_diagram", args)
    (folder / files[0]).write_text(original[0])
    print("版本、路径和警告变化后，原标注与旁表仍通过校验。")

    raw["scopes"]["top"]["edges"][0]["net"] = "fake"
    reject("原始线网篡改", 0, raw, "ir_raw.json 的原始摘要不匹配")
    for label, change in [
        ("映射漏边", lambda m: m["edges"].pop()),
        ("重复边", lambda m: m["edges"].append(m["edges"][0])),
        ("虚构边", lambda m: m["edges"][0]["raw_edge_ids"].append("top::fake")),
        ("伪造端点", lambda m: m["edges"][0].update(from_instance="fake")),
        ("负载数篡改", lambda m: m["hidden_globals"][0].update(fanout=999)),
        ("删除展开作用域", lambda m: m["scopes"].pop()),
    ]:
        copy = deepcopy(mapping)
        change(copy)
        reject(label, 1, copy)
    reject(
        "未登记节点", 2, svg.replace("</svg>", '<g id="node__fake"><rect width="5" height="5"/></g></svg>')
    )
    reject("图例缺失", 2, svg.replace("top.clk", "top.fake"))
    reverse = next(e["id"] for e in raw["scopes"]["top"]["edges"] if e["net"] == "r1")
    ann["bus_groups"][0]["edge_ids"].append(reverse)
    reject("反向握手混入总线", 3, ann)
    (folder / "invalid.json").write_text(json.dumps(ann))
    run(folder, "render_diagram", ["--raw", files[0], "--annotations", "invalid.json"], 1)


def main():
    with tempfile.TemporaryDirectory(prefix="rtl2diagram_") as temp:
        folder = Path(temp)
        run(folder, "parse_verilog", [CASES / "failure"], 1)
        assert not (folder / "ir_raw.json").exists()
        print("语法错误用例退出码 1，未生成事实层。")
        for case, counts in [("edge", {"top": 9}), ("normal", {"top": 21, "comp_unit": 12})]:
            run(folder, "parse_verilog", [CASES / case])
            check(folder, case, counts)
        raw = json.loads((folder / "ir_raw.json").read_text())
        ann = dict(
            schema_version="2.0",
            raw_digest=raw["raw_digest"],
            expand_modules=["u_comp"],
            global_signals=[],
            bus_groups=[],
        )
        for scope, view in raw["scopes"].items():
            for net, kind in (("clk", "clock"), ("rst_n", "reset")):
                ids = [e["id"] for e in view["edges"] if e["net"] == net]
                ann["global_signals"].append(dict(net=net, kind=kind, scope=scope, edge_ids=ids))
            for suffix in ["1", "2"] if scope == "top" else [""]:
                ids = [e["id"] for e in view["edges"] if e["net"] in ("d" + suffix, "v" + suffix)]
                ann["bus_groups"].append(dict(scope=scope, edge_ids=ids, label="Stream"))
        (folder / "ir_annotations.json").write_text(json.dumps(ann))
        check(folder, "normal 展开", counts, "ir_annotations.json")
        tamper(folder)
        (folder / "config.svh").write_text("`define W `BITS\n")
        (folder / "demo.sv").write_text('`include "config.svh"\nmodule demo(input [`W-1:0] a); endmodule\n')
        run(folder, "parse_verilog", ["-I", folder, "-D", "BITS=13", "demo.sv"])
        assert (
            json.loads((folder / "ir_raw.json").read_text())["modules"]["demo"]["ports"][0]["width_bits"]
            == 13
        )
        run(folder, "parse_verilog", [TINY / "rtl", "--top", "tinyriscv_soc_top"])
        check(
            folder,
            "TinyRISCV",
            dict(
                tinyriscv_soc_top=84,
                tinyriscv=112,
                id_ex=65,
                if_id=15,
                jtag_top=24,
                jtag_dm=13,
                jtag_driver=10,
            ),
            TINY / "ir_annotations.json",
        )
        assert not list(folder.rglob("obj_dir"))
        print("全部回归通过，无残留 obj_dir。")


if __name__ == "__main__":
    main()
