"""多 Agent 任务的输入清单和版本标识。目录筛查不能替代宿主的访问控制。"""

import hashlib
import json
from pathlib import Path


RTL_INPUTS = frozenset(
    ".v .sv .scala .vhd .vhdl .bsv .py .vh .svh .inc .f .flist .vlt .mem .hex .mif".split()
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def key_for(*values):
    return digest(json.dumps(values, sort_keys=True, ensure_ascii=False).encode())[:24]


def snapshot_binding(raw, source_key, base):
    """解析配置和文件顺序不一定反映在结构摘要中，交接时一并比对。"""
    build = key_for(
        source_key,
        base,
        raw["raw_digest"],
        raw["source_files"],
        raw["config"],
        raw["parse_warnings"],
        raw["parser"],
    )
    if "analysis_level" in raw:
        build = key_for(
            build,
            raw["analysis_level"],
            raw["capabilities"],
            raw.get("semantic_sources"),
        )
    return {"id": source_key, "base": base, "build": build}


def require_inside(root, paths):
    for path in paths:
        if not Path(path).resolve().is_relative_to(root):
            raise ValueError(f"编译输入不在 RTL 快照中：{path}")


def snapshot(root):
    """源码位置用快照相对路径，连同头文件、列表和存储初始化文件一起核对。"""
    files, lines = {}, {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(
                f"请在 RTL 快照中放入实际文件，不能使用符号链接：{path.name}"
            )
        if path.is_dir():
            continue
        if not path.is_file() or path.suffix.lower() not in RTL_INPUTS:
            raise ValueError(
                f"快照应只含 RTL 及必要的编译输入，发现其他文件：{path.name}"
            )
        if path.suffix.lower() == ".py":
            from .parsing.static.python_hdl import is_hdl_python_file

            if not is_hdl_python_file(path):
                raise ValueError(f"快照中存在未识别为 HDL 的 Python 文件：{path.name}")
        name = path.relative_to(root).as_posix()
        data = path.read_bytes()
        files[name] = digest(data)
        lines[name] = len(data.splitlines())
    if not any(
        Path(p).suffix.lower()
        in {".v", ".sv", ".scala", ".vhd", ".vhdl", ".bsv", ".py"}
        for p in files
    ):
        raise ValueError("请指定包含 HDL 源码的独立 RTL 快照目录")
    return key_for(files), lines
