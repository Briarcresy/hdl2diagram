#!/usr/bin/env python3
"""为宿主分派 RTL 绘图任务并复核交接件。调度和权限隔离由宿主完成。"""

import argparse
import json
from pathlib import Path
import secrets
import subprocess
from types import SimpleNamespace
import xml.etree.ElementTree as ET

if __package__:
    from .hdl2diagram import architecture_ir, team_packets
    from . import (
        design_book,
        design_check,
        design_view,
        svg_check,
    )
    from .hdl2diagram.rtl_snapshot import snapshot_binding, digest, key_for, snapshot
    from .hdl2diagram.hardware_ir import compute_canonical_digest
else:
    from hdl2diagram import architecture_ir
    import design_book
    import design_check
    import design_view
    import svg_check
    from hdl2diagram import team_packets
    from hdl2diagram.rtl_snapshot import snapshot_binding, digest, key_for, snapshot
    from hdl2diagram.hardware_ir import compute_canonical_digest


FAILURES = (
    ValueError,
    LookupError,
    TypeError,
    AttributeError,
    OSError,
    ET.ParseError,
    subprocess.TimeoutExpired,
    RecursionError,
)
ISOLATION = ("strict", "worktree", "logical")
MODES = ("design", "presentation")
STAGES = ("analysis", "view", "drawing")
REVIEWS = {"semantic": ("normal", "corner"), "visual": ("overview", "detail")}


def init(args, source_key, sources):
    if not args.coordinator or args.coordinator == args.agent:
        raise ValueError("请提供协调者的真实 ID，并将解析委派给不同的子 Agent")
    if args.book and args.mode == "presentation":
        raise ValueError("--book 只用于设计图")
    if (args.recursive or args.page_size is not None) and not args.book:
        raise ValueError("--recursive 和 --page-size 需要 --book")
    if args.page_size is not None and args.page_size < 1:
        raise ValueError("每页图元数量必须为正")
    if not args.goal.strip():
        raise ValueError("请给出绘图目的与交付要求")
    if args.ir:
        if args.config:
            raise ValueError("使用完整 IR 时不能另行指定配置")
        data = args.ir.read_bytes()
        raw = json.loads(data)
        top = raw["top_module"]
        config = raw["config"]
        design_view.resolve(raw, args.scope)
        if raw.get("raw_digest") != compute_canonical_digest(raw):
            raise ValueError("完整 IR 的结构摘要不符，请从本次 RTL 快照重新解析")
        if raw.get("snapshot", {}).get("id") != source_key:
            raise ValueError("IR 与本次 RTL 快照不符，请用 --snapshot-root 重新解析")
        base = Path(raw["snapshot"]["base"])
        if raw["snapshot"] != snapshot_binding(raw, source_key, base.as_posix()):
            raise ValueError("编译配置、文件顺序或诊断已改变，请重新解析")
        if not raw["source_files"] or any(
            (base / n).as_posix() not in sources for n in raw["source_files"]
        ):
            raise ValueError("IR 源文件清单与 RTL 快照不符")
    else:
        if (
            args.mode != "presentation"
            or not (args.config or "").strip()
            or not args.top.strip()
        ):
            raise ValueError("只有展示图可直接读源码，需同时指定 --top 与 --config")
        top, config, data = args.top, args.config, None
        if args.scope and args.scope != top and not args.scope.startswith(top + "."):
            raise ValueError("作用域须从顶层开始")
    request = dict(
        version="team/2",
        coordinator=args.coordinator,
        nonce=secrets.token_hex(8),
        mode=args.mode,
        goal=args.goal,
        preferred_isolation=next(
            level
            for level in ISOLATION
            if level in (args.available_isolation or ["logical"])
        ),
        top=top,
        scope=args.scope or top,
        config=config,
        rtl=source_key,
        hardware=digest(data) if data else None,
        book=dict(recursive=args.recursive, size=args.page_size or 32)
        if args.book
        else None,
        english_only=not args.allow_non_english,
        warn_instance_names=not args.allow_rtl_names,
    )
    request["job"] = key_for(request)
    args.team.mkdir(parents=True, exist_ok=False)
    if data:
        (args.team / "hardware.json").write_bytes(data)
    team_packets.write_json(args.team / "request.json", request)
    team_packets.record(
        args.team,
        request["job"],
        "request.json",
        request["job"],
        "analysis",
        args.agent,
    )


def load_job(team, source_key):
    req = design_view.read_json(team / "request.json")
    job = req.pop("job")
    if (
        req.get("version") != "team/2"
        or not req.get("coordinator")
        or job != key_for(req)
        or req.get("mode") not in (*MODES, "both")
    ):
        raise ValueError("任务配置已改变，请用新目录重新初始化")
    req["job"] = job
    if req["rtl"] != source_key:
        raise ValueError("RTL 或编译输入已改变，请重新解析并建立新任务")
    raw = None
    if req["hardware"]:
        data = (team / "hardware.json").read_bytes()
        if digest(data) != req["hardware"]:
            raise ValueError("Hardware IR 已改变，请重新建立任务")
        raw = json.loads(data)
    return req, raw


def check_presentation(request, view, path):
    args = SimpleNamespace(
        svg=path,
        design=False,
        bbox_check=True,
        english_only=request["english_only"],
        warn_instance_names=request["warn_instance_names"],
    )
    errors, warnings, info = [], [], []
    svg_check.inspect(args, errors, warnings, info)
    if errors or warnings:
        raise ValueError("；".join(errors + warnings))
    architecture_ir.check_coverage(view, path)
    return info + view["unknowns"]


def check_design(raw, view, path, request):
    if request["book"]:
        pages = design_book.build_book(raw, scope=request["scope"], **request["book"])
        result = design_book.inspect_book(pages, path)
    else:
        result = design_check.audit(raw, view, path)
    issues = (
        result.get("diagnostics") or result.get("errors") or result.get("warnings", [])
    )
    if result["status"] == "failed":
        raise ValueError(json.dumps(issues, ensure_ascii=False))
    return issues


def task(role, inputs, output, **fields):
    return dict(role=role, inputs=["request.json", *inputs], output=output, **fields)


def read_review(path, role, revision, sources):
    report = design_view.read_json(path)
    if report.get("revision") != revision or report.get("role") != role:
        raise ValueError(f"{role} 审查报告与当前版本或角色不符")
    verdict = report.get("verdict")
    if verdict not in ("pass", "revise", "partial"):
        raise ValueError(f"{role} 审查结论须为 pass、revise 或 partial")
    for field in REVIEWS[role]:
        architecture_ir.required_text(report, field)
    if role == "semantic" and (verdict != "partial" or report.get("rtl")):
        architecture_ir.evidence(report, sources)
    findings = report.get("findings")
    if not isinstance(findings, list) or bool(findings) != (verdict == "revise"):
        raise ValueError(f"{role} 仅 revise 时 findings 必须非空，其他结论填写 []")
    for item in findings:
        if item.get("stage") not in STAGES:
            raise ValueError("返工阶段须为 analysis、view 或 drawing")
        for field in ("at", "issue", "expected"):
            architecture_ir.required_text(item, field)
    if verdict == "partial":
        architecture_ir.required_text(report, "reason")
    return report


def repair(team, assignment, feedback, previous=False):
    """把返工绑定到被退回的原件。只向原制作角色提供已过自动检查的上一版。"""
    output = assignment["output"]
    inputs = assignment["inputs"] + ([output] if previous else [])
    return dict(
        assignment,
        inputs=inputs,
        feedback=feedback,
        replaces=team_packets.fingerprint(team / output),
    )


def review(team, mode, revision, inputs, candidate, issues, records, sources):
    pending, findings, errors, incomplete = [], [], [], []
    reviewers = {}
    for role in REVIEWS:
        output = f"{mode}/reviews/{revision}/{role}.json"
        path = team / output
        # 视觉审查不接收分析意见，两个审查人都看不到对方的报告。
        given = inputs if role == "semantic" else []
        assignment = task(role, [*given, candidate], output, revision=revision)
        if not path.exists():
            pending.append(assignment)
            continue
        try:
            report = read_review(path, role, revision, sources)
            agents = team_packets.authors(records, output, digest(path.read_bytes()))
        except FAILURES as exc:
            errors.append(f"{role}：{exc}")
            pending.append(repair(team, assignment, str(exc)))
            continue
        reviewers[role] = sorted(agents)
        findings.extend(report["findings"])
        if report["verdict"] == "partial":
            issues.append(report["reason"])
            incomplete.append(repair(team, assignment, report["reason"]))
    result = dict(
        revision=revision, candidate=candidate, limitations=issues, reviewers=reviewers
    )
    if any(f["stage"] == "analysis" for f in findings):
        return dict(result, status="revise", stage="analysis", findings=findings)
    if errors:
        return dict(
            result,
            status="revise",
            stage="review",
            error="；".join(errors),
            tasks=pending,
        )
    if pending:
        return dict(result, status="work", tasks=pending)
    if findings:
        stage = min((f["stage"] for f in findings), key=STAGES.index)
        return dict(result, status="revise", stage=stage, findings=findings)
    if incomplete:
        result["tasks"] = incomplete
    return dict(result, status="partial" if issues else "ready")


def branch(team, req, raw, sources, mode, records):
    """由当前交接件推导进度，不存可过期的“已通过”标记。"""
    design = mode == "design"
    book = design and req["book"]
    inputs = ["RTL"] + (["hardware.json"] if raw else [])
    view_file = "design/view.json" if design else "presentation/architecture.json"
    organize = task("structure" if design else "architecture", inputs, view_file)
    view = None
    if not book:
        path = team / view_file
        if not path.exists():
            return dict(status="work", tasks=[organize])
        try:
            view = design_view.read_json(path)
            if design:
                if view != design_view.build_view(raw, req["scope"]):
                    raise ValueError("设计视图与本次作用域或配置不符")
            else:
                architecture_ir.validate(view, req, sources)
            team_packets.authors(records, view_file, digest(path.read_bytes()))
        except FAILURES as exc:
            return dict(
                status="revise",
                stage="view",
                error=str(exc),
                tasks=[repair(team, organize, str(exc))],
            )
        inputs.append(view_file)

    # 更改视图即换用新的绘图目录，旧图不会误入下一轮。
    version = key_for(req["job"], mode, view)
    candidate = f"{mode}/{version}/" + ("book" if book else "diagram.svg")
    draw = task(
        "schematic" if design else "illustration",
        ["hardware.json" if book else view_file],
        candidate,
    )
    path = team / candidate
    if not path.exists():
        return dict(status="work", tasks=[draw])
    content = team_packets.fingerprint(path)
    try:
        team_packets.authors(records, candidate, content)
        issues = (
            check_design(raw, view, path, req)
            if design
            else check_presentation(req, view, path)
        )
    except FAILURES as exc:
        return dict(
            status="revise",
            stage="drawing",
            error=str(exc),
            tasks=[repair(team, draw, str(exc))],
        )
    result = review(
        team,
        mode,
        key_for(version, content),
        inputs,
        candidate,
        issues,
        records,
        sources,
    )
    if result.get("stage") in ("view", "drawing"):
        assignment = organize if result["stage"] == "view" and not book else draw
        result["tasks"] = [repair(team, assignment, result["findings"], previous=True)]
    return result


def inspect(args):
    rtl, team = args.rtl.resolve(), args.team.resolve()
    if team == rtl or rtl in team.parents or team in rtl.parents:
        raise ValueError("RTL 快照与协调目录必须相互独立")
    if args.packets:
        dest = args.packets.resolve()
        if any(d in dest.parents or d.is_relative_to(dest) for d in (team, rtl)):
            raise ValueError("派工包须放在协调目录和 RTL 快照之外")
        if args.packets.exists() or args.packets.is_symlink():
            raise ValueError("请为派工包另选新目录")
    if args.command in ("init", "submit") and not args.agent:
        raise ValueError("请提供宿主任命的 Agent ID")
    source_key, sources = snapshot(rtl)
    if args.command == "init":
        init(args, source_key, sources)
    if any(
        path.is_symlink() or not (path.is_file() or path.is_dir())
        for path in team.rglob("*")
    ):
        raise ValueError("协调目录只能包含普通文件和目录")
    req, raw = load_job(team, source_key)
    preferred = req.get("preferred_isolation", "logical")
    modes = MODES if req["mode"] == "both" else [req["mode"]]
    records = team_packets.receipts(team, req["job"])
    team_packets.authors(records, "request.json", req["job"])
    if any(r["agent"] == req["coordinator"] for r in records) or (
        args.command == "submit" and args.agent == req["coordinator"]
    ):
        raise ValueError("协调者只负责派工与验收，不能提交解析、制作或审查产物")
    branches = {m: branch(team, req, raw, sources, m, records) for m in modes}
    # 共享的解析结论一旦被推翻，两份图都需要以新任务为准。
    for failed in branches.values():
        if failed.get("stage") == "analysis":
            detail = dict(
                status="revise", stage="analysis", findings=failed["findings"]
            )
            return dict(
                job=req["job"],
                preferred_isolation=preferred,
                status="revise",
                branches={m: detail for m in modes},
            )
    if args.command == "submit":
        return team_packets.submit(
            args.packet,
            team,
            req["job"],
            branches,
            args.agent,
            records,
            REVIEWS,
            args.isolation,
        )
    status = next(
        s
        for s in ("revise", "work", "partial", "ready")
        if any(b["status"] == s for b in branches.values())
    )
    if args.packets and any(b.get("tasks") for b in branches.values()):
        team_packets.export(args.packets, team, rtl, req["job"], branches)
    # 仅根据本轮视图、候选图及对应审查版本汇总，旧版回执保留在历史中。
    outputs = {"design/view.json", "presentation/architecture.json"}
    for mode, state in branches.items():
        if "candidate" in state:
            outputs.add(state["candidate"])
            outputs.update(
                f"{mode}/reviews/{state['revision']}/{role}.json"
                for role in state["reviewers"]
            )
    actual = {
        r["output"]: r.get("isolation", "unknown")
        for r in records
        if r["output"] in outputs
        and (team / r["output"]).exists()
        and team_packets.fingerprint(team / r["output"]) == r["digest"]
    }
    return dict(
        job=req["job"],
        status=status,
        preferred_isolation=preferred,
        actual_isolation=actual,
        branches=branches,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    start = sub.add_parser("init", help="冻结输入，创建新任务并列出首批分工")
    check = sub.add_parser("next", help="只读复查，列出下一批分工或返工原因")
    intake = sub.add_parser("submit", help="按宿主确认的身份回收一份当前派工结果")
    intake.add_argument(
        "--packet", type=Path, required=True, help="单个角色的派工包根目录"
    )
    start.add_argument(
        "--coordinator", type=str.strip, required=True, help="主 Agent 的实际宿主 ID"
    )
    for cmd in (start, intake):
        cmd.add_argument(
            "--agent",
            type=str.strip,
            required=True,
            help="解析者或本次交件者的实际宿主 ID",
        )
    for cmd in (start, check):
        cmd.add_argument("--packets", type=Path, help="按角色将本轮待办导出到新目录")
    for cmd in (start, check, intake):
        cmd.add_argument("--team", required=True, type=Path, help="协调目录")
        cmd.add_argument(
            "--rtl", required=True, type=Path, help="只含 RTL 和编译输入的快照目录"
        )
    start.add_argument(
        "--available-isolation",
        action="append",
        choices=ISOLATION,
        help="宿主已确认可用的隔离等级，可重复指定，按 strict、worktree、logical 优先选择，默认 logical",
    )
    intake.add_argument(
        "--isolation",
        choices=ISOLATION,
        default="logical",
        help="本次派工实际使用的隔离等级，默认 logical，与 next --strict 无关",
    )
    start.add_argument("--mode", choices=(*MODES, "both"), required=True)
    start.add_argument("--goal", required=True, help="范围、读者、目标尺寸及其他要求")
    source = start.add_mutually_exclusive_group(required=True)
    source.add_argument("--ir", type=Path, help="本次解析的完整 Hardware IR")
    source.add_argument("--top", help="仅展示模式直接精读 RTL 时使用")
    start.add_argument("--config", help="直接精读时声明有效参数、宏和限制")
    start.add_argument("--scope", help="目标实例路径，默认顶层")
    start.add_argument("--book", action="store_true", help="设计图改用图册")
    start.add_argument("--recursive", action="store_true")
    start.add_argument("--page-size", type=int)
    start.add_argument("--allow-non-english", action="store_true")
    start.add_argument("--allow-rtl-names", action="store_true")
    check.add_argument("--strict", action="store_true", help="仅 ready 返回零")
    start.set_defaults(strict=False)
    intake.set_defaults(strict=False, packets=None)
    args = parser.parse_args()
    try:
        result = inspect(args)
    except FAILURES as exc:
        result = dict(status="blocked", error=str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] in ("blocked", "revise") or (
        args.strict and result["status"] != "ready"
    ):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
