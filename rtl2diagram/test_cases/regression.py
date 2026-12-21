"""在隔离目录中检查架构摘要、SVG 诊断和 PNG 导出。"""

import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile

CASES = Path(__file__).resolve().parent
SCRIPTS = CASES.parent / "scripts"


def run(folder, script, *args, code=0):
    result = subprocess.run(
        [sys.executable, SCRIPTS / (script + ".py"), *args],
        cwd=folder,
        env={**os.environ, "TMPDIR": str(folder)},
        capture_output=True,
        text=True,
    )
    if result.returncode != code:
        raise RuntimeError(
            f"{script} {args} 返回 {result.returncode}，预期 {code}\n{result.stdout}{result.stderr}"
        )
    return result


def digests(folder):
    cases = {
        "normal": "top",
        "edge": "top",
        "tinyriscv": "tinyriscv_soc_top",
        "nvdla": "HLS_fp17_add",
        "occamy": "spi_host_core",
    }
    for case, top in cases.items():
        src = CASES / case if top == "top" else CASES / "open_source" / case
        args = ["--top", top, "-I", src, src]
        run(folder, "parse_verilog", *args)
        raw = (folder / "ir_raw.json").read_bytes()
        full = json.loads(raw)
        summary = run(folder, "parse_verilog", "--brief", *args).stdout
        data = json.loads(summary)
        md = run(folder, "parse_verilog", "--brief", "--format", "md", *args).stdout
        assert data["top_module"] == top and md.startswith("# " + top + "\n")
        assert data["module_count"] == len(full["modules"]) == len(data["modules"])
        assert (
            data["scope_count"]
            == len(full["scopes"])
            == len(data["connections_summary"])
        )
        assert data["modules"][top]["children"] and data["connections_summary"][top]
        assert max(len(summary.encode()), len(md.encode())) < len(raw) // 2
        assert "raw_digest" not in summary and "## 模块" in md
        print(
            f"{case}: JSON {len(summary.encode())} B, Markdown {len(md.encode())} B ({len(md.splitlines())} 行), 完整 {len(raw)} B"
        )
    result = run(folder, "parse_verilog", "--brief", CASES / "failure", code=1)
    assert "错误" in result.stderr and "Traceback" not in result.stderr
    run(folder, "parse_verilog", "--brief", CASES / "edge", "-o", "edge.md")
    assert "tap ×2" in (folder / "edge.md").read_text()


def png_size(path):
    data = path.read_bytes()
    assert data.startswith(b"\x89PNG\r\n\x1a\n") and data[-8:-4] == b"IEND"
    return struct.unpack(">II", data[16:24])


def graphics(folder):
    svg = folder / "sample.svg"
    sample = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 100"><rect width="200" height="100" fill="white"/><text x="10" y="40">CPU</text></svg>'

    def check(content, *flags, code=0):
        svg.write_text(content)
        result = json.loads(
            run(folder, "svg_check", "--svg", svg, *flags, code=code).stdout
        )
        assert result["ok"] == (code == 0)
        return result

    for bad in [
        "<svg>",
        "<svg/>",
        '<svg viewBox="0 0 -1 1"/>',
        "<html/>",
        '<g id="a"/><g id="a"/>',
        "<script/>",
        '<image href="https://example.org"/>',
        '<use href="javascript:foo"/>',
        "<text><tspan>核心</tspan></text>",
    ]:
        content = (
            bad
            if bad.startswith(("<svg", "<html"))
            else sample.replace("</svg>", bad + "</svg>")
        )
        assert check(content, "--english-only", code=1)["errors"]
    clutter = sample.replace("CPU", "u_foo core_inst")
    assert check(clutter, "--warn-instance-names")["warning_count"] == 2
    check(clutter, "--warn-instance-names", "--strict", code=1)
    conflict = sample.replace(
        "</svg>", '<text x="10" y="40">CPU</text><circle cx="210" cy="20" r="4"/></svg>'
    )
    result = check(conflict, "--bbox-check")
    if shutil.which("inkscape"):
        assert result["warning_count"] >= 2, result
    else:
        assert result["info"]
    check(sample, "--bbox-check", "--strict", "--english-only")
    run(
        folder,
        "export_png",
        "--svg",
        svg,
        "-o",
        "page.png",
        "--quadrants",
        "parts",
        "--crop",
        "1,1,40,20",
    )
    w, h = png_size(folder / "page.png")
    assert png_size(folder / "page_crop1.png") == (40, 20)
    for name in ("tl", "tr", "bl", "br"):
        x, y = png_size(folder / "parts" / (name + ".png"))
        assert w / 2 < x < w and h / 2 < y < h


def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        digests(folder)
        graphics(folder)
        expected = {
            "ir_raw.json",
            "edge.md",
            "sample.svg",
            "page.png",
            "page_crop1.png",
            "parts",
        }
        expected.update(f"parts/{name}.png" for name in ("tl", "tr", "bl", "br"))
        actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*")}
        assert actual == expected, actual ^ expected
    assert not folder.exists()
    print("摘要、预期失败、SVG 检查、PNG 和临时文件清理均通过。")


if __name__ == "__main__":
    main()
