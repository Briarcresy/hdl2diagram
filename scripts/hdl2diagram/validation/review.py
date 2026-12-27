"""检查独立审查报告与任务版本、语言和证据的对应关系。"""

from ..common.io import read_json
from ..ir import architecture as architecture_ir

STAGES = ("inputs", "architecture", "illustration")
REVIEWS = {"semantic": ("normal", "corner"), "visual": ("overview", "detail")}


def read_review(path, role, revision, sources, languages):
    report = read_json(path)
    if report.get("revision") != revision or report.get("role") != role:
        raise ValueError(f"{role} 审查报告与当前版本或角色不符")
    if len(languages) > 1 and report.get("languages") != languages:
        raise ValueError("双语报告须确认两版均已核对，languages 应与请求一致")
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
            raise ValueError("返工阶段须为 inputs、architecture 或 illustration")
        for field in ("at", "issue", "expected"):
            architecture_ir.required_text(item, field)
    if verdict == "partial":
        architecture_ir.required_text(report, "reason")
    return report
