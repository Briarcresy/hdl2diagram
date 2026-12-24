"""为各角色准备最小输入，在协调端核对派工单与回传件。宿主负责隔离与身份确认。"""

import json
from pathlib import Path
import shutil
import tempfile

from .rtl_snapshot import digest, key_for

if "." in __package__:
    from ..design_view import create_file, read_json
else:
    from design_view import create_file, read_json


def write_json(path, value):
    create_file(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def local_task(job, mode, assignment):
    inputs = ["project" if f == "RTL" else "in/" + f for f in assignment["inputs"]]
    return dict(
        assignment,
        mode=mode,
        ticket=key_for(job, mode, assignment),
        inputs=inputs,
        output="out/" + Path(assignment["output"]).name,
    )


def export(directory, team, rtl, job, branches):
    """仅为需要回查源码的角色提供 project，输入与写入目录分开。"""
    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=directory.parent) as tmp:
        stage = Path(tmp) / "packets"
        for mode, info in branches.items():
            for assignment in info.get("tasks", []):
                local = local_task(job, mode, assignment)
                root = stage / mode / local["role"]
                (root / "out").mkdir(parents=True)
                for name, target in zip(assignment["inputs"], local["inputs"]):
                    src = rtl if name == "RTL" else team / name
                    dest = root / target
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    if src.is_dir():
                        shutil.copytree(src, dest, symlinks=True)
                        if any(f.is_symlink() for f in dest.rglob("*")):
                            raise ValueError("派工输入发生变化，发现符号链接")
                    else:
                        shutil.copyfile(src, dest)
                write_json(root / "task.json", local)
        if stage.exists():
            stage.rename(directory)


def fingerprint(path):
    if path.is_symlink():
        raise ValueError("不接收符号链接")
    if path.name != "book":
        if not path.is_file():
            raise ValueError(f"需要普通文件：{path.name}")
        return digest(path.read_bytes())
    files = sorted(path.iterdir())
    if not files or any(
        f.is_symlink()
        or not f.is_file()
        or (f.name != "index.md" and f.suffix != ".svg")
        for f in files
    ):
        raise ValueError("图册只能包含 index.md 和各页 SVG")
    return key_for([(f.name, digest(f.read_bytes())) for f in files])


def record(team, job, output, hash_value, role, agent, isolation=None):
    receipt = dict(job=job, output=output, digest=hash_value, role=role, agent=agent)
    if isolation is not None:
        receipt["isolation"] = isolation
    path = team / "receipts" / (key_for(receipt) + ".json")
    if not path.exists():
        write_json(path, receipt)


def receipts(team, job):
    records = []
    for path in (team / "receipts").glob("*.json"):
        item = read_json(path)
        if path.stem != key_for(item) or item["job"] != job:
            raise ValueError("回执与本次任务不符")
        records.append(item)
    return records


def authors(records, output, hash_value):
    agents = {
        r["agent"]
        for r in records
        if r["output"] == output and r["digest"] == hash_value
    }
    if not agents:
        raise ValueError(f"{output} 未经 submit 回收或已被修改，请重新派工")
    return agents


STAGES = {
    "analysis": "analysis",
    "structure": "view",
    "architecture": "view",
    "schematic": "drawing",
    "illustration": "drawing",
    "semantic": "semantic",
    "visual": "visual",
}


def check_roles(records):
    """同一任务内，跨模式和返工轮次均按宿主身份隔离阶段。"""
    assigned = {}
    for record in records:
        agent = record["agent"]
        stage = STAGES[record["role"]]
        if assigned.setdefault(agent, stage) != stage:
            raise ValueError("解析、视图组织、绘图、语义审查和视觉审查须由不同的子 Agent 承担")


def submit(
    packet, team, job, branches, agent, records, isolation="logical"
):
    """按当前待办反查目标路径。只接收指定产物，不信任工作端提供的路径和身份。"""
    if (
        packet.is_symlink()
        or (packet / "task.json").is_symlink()
        or not (packet / "task.json").is_file()
    ):
        raise ValueError("请使用原始派工单")
    local = read_json(packet / "task.json")
    mode = local["mode"]
    for assignment in branches.get(mode, {}).get("tasks", []):
        if local == local_task(job, mode, assignment):
            break
    else:
        raise ValueError("派工单与当前待办不符，可能已回收或上游已更新")
    role, output = assignment["role"], assignment["output"]
    check_roles([*records, {"agent": agent, "role": role}])
    out = packet / "out"
    src = out / Path(output).name
    if out.is_symlink() or not out.is_dir() or list(out.iterdir()) != [src]:
        raise ValueError(f"out 中应只有 {src.name}")
    expected = fingerprint(src)
    dest = team / output
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / src.name
        if src.is_dir():
            shutil.copytree(src, stage, symlinks=True)
        else:
            shutil.copyfile(src, stage, follow_symlinks=False)
        if fingerprint(stage) != expected:
            raise ValueError("交接件已改变或目标已存在，请重新查看待办")
        previous = assignment.get("replaces")
        if not previous and dest.exists():
            raise ValueError("该任务已交件")
        if previous and (previous == expected or previous != fingerprint(dest)):
            raise ValueError("返工件未修改或已过期，请重新查看待办")
        record(team, job, output, expected, role, agent, isolation)
        if previous:
            history = team / "history"
            history.mkdir(exist_ok=True)
            archive = Path(tempfile.mkdtemp(prefix=role + "-", dir=history)) / dest.name
            dest.rename(archive)
        try:
            stage.rename(dest)
        except OSError:
            if previous:
                archive.rename(dest)
            raise
    return dict(
        status="received", isolation=isolation, mode=mode, role=role, output=output
    )
