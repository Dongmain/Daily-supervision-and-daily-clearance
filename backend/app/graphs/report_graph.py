from __future__ import annotations

from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from app.data.demo_seed import DEFAULT_TASKS
from app.models.schemas import ReportSubmissionResponse, TaskItem, VerificationResult
from app.services.llm_factory import get_model_name, invoke_structured_json


class ReportPayload(BaseModel):
    provider: str
    report_text: str
    attachments: list[dict[str, Any]]
    tasks: list[TaskItem]


class ProgressItem(BaseModel):
    task_name: str
    status: str
    mention: str


class ParsedReport(BaseModel):
    parsed_summary: str
    progress_items: list[ProgressItem]


class ReportGraphState(TypedDict, total=False):
    payload: ReportPayload
    parsed_summary: str
    progress_items: list[ProgressItem]
    results: list[VerificationResult]
    blocking_issue: Optional[str]
    blocking_reason: Optional[str]


PARSE_REPORT_PROMPT = """
你是一名工作复盘解析助手。
请将员工的自然语言汇报拆成结构化任务进展，优先识别完成、延期、待跟进三类状态。
必须覆盖汇报中提到的所有任务进展。
""".strip()


def parse_report(state: ReportGraphState) -> Dict[str, Any]:
    payload = state["payload"]
    fallback_payload = {
        "parsed_summary": "识别到招聘计划已提交、猎头约谈延期、运营岗终面已完成。",
        "progress_items": [
            {
                "task_name": payload.tasks[0].task_name,
                "status": "completed",
                "mention": "AI 原生高潜新人招聘计划初稿已完成并上传。",
            },
            {
                "task_name": payload.tasks[1].task_name,
                "status": "delayed",
                "mention": "科锐国际猎头总监临时改期到下周二。",
            },
            {
                "task_name": payload.tasks[2].task_name,
                "status": "completed",
                "mention": "3 个运营岗终面已完成。",
            },
        ],
    }
    tasks_text = "\n".join([f"- {task.task_name}" for task in payload.tasks])
    parsed = invoke_structured_json(
        provider=payload.provider,
        schema=ParsedReport,
        system_prompt=PARSE_REPORT_PROMPT,
        user_prompt=f"今日任务：\n{tasks_text}\n\n员工汇报：\n{payload.report_text}",
        fallback_payload=fallback_payload,
    )
    return {
        "parsed_summary": parsed.parsed_summary,
        "progress_items": parsed.progress_items,
    }


def _match_attachment(attachments: list[dict[str, Any]], keywords: list[str]) -> bool:
    for attachment in attachments:
        filename = attachment["filename"].lower()
        if any(keyword.lower() in filename for keyword in keywords):
            return True
    return False


def verify_report(state: ReportGraphState) -> Dict[str, Any]:
    payload = state["payload"]
    attachments = payload.attachments
    results: list[VerificationResult] = []
    blocking_issue = None
    blocking_reason = None

    for task in payload.tasks:
        progress = next(
            (item for item in state["progress_items"] if item.task_name == task.task_name),
            None,
        )
        status = progress.status if progress else "pending"
        evidence_verified = False
        quality_level = "standard"
        next_action = None
        feedback = "暂无提交信息。"

        if "招聘计划" in task.task_name:
            evidence_verified = _match_attachment(attachments, ["招聘计划", "plan", "专项招聘"])
            if status == "completed" and evidence_verified:
                quality_level = "excellent"
                feedback = "当日凭证已核验附件《专项招聘计划》，结构完整，可作为后续推进底稿。"
            elif status == "completed":
                feedback = "文本声称已完成招聘计划，但未找到对应方案附件。"
                blocking_issue = "AI 校验未通过：日常任务凭证缺失"
        elif "猎头" in task.task_name:
            if status == "delayed":
                feedback = "猎头机构负责人临时改期，已识别为延期。"
                next_action = "已自动生成下周二待办：确认科锐国际猎头总监拜访事宜。"
                quality_level = "substandard"
            else:
                feedback = "待补充合作推进记录。"
                quality_level = "substandard"
        else:
            evidence_verified = _match_attachment(attachments, ["面试评价表", "评价表", "interview"])
            if status == "completed" and evidence_verified:
                feedback = "已核验面试评价表，面试结果真实有效。"
            elif status == "completed":
                feedback = "系统识别到终面已完成，但未找到《面试评价表》附件。"
                blocking_issue = "AI 校验未通过：日常任务凭证缺失"
                blocking_reason = (
                    "您的【专项招聘计划】已核实通过，但系统识别到您声明【运营岗终面】已完成，"
                    "按照验收标准，必须上传《面试评价表》附件或截图。当前未检测到相关面试凭证。"
                )

        mapped_status = status
        if status == "completed" and not evidence_verified:
            mapped_status = "blocked"

        results.append(
            VerificationResult(
                task_name=task.task_name,
                status=mapped_status,  # type: ignore[arg-type]
                evidence_verified=evidence_verified,
                quality_level=quality_level,  # type: ignore[arg-type]
                feedback=feedback,
                next_action=next_action,
                task_type=task.task_type,
            )
        )

    return {
        "results": results,
        "blocking_issue": blocking_issue,
        "blocking_reason": blocking_reason,
    }


def build_graph():
    graph = StateGraph(ReportGraphState)
    graph.add_node("parse_report", parse_report)
    graph.add_node("verify_report", verify_report)
    graph.add_edge(START, "parse_report")
    graph.add_edge("parse_report", "verify_report")
    graph.add_edge("verify_report", END)
    return graph.compile()


REPORT_GRAPH = build_graph()


def run_report_graph(payload: ReportPayload) -> ReportSubmissionResponse:
    if not payload.tasks:
        payload.tasks = [TaskItem.model_validate(item) for item in DEFAULT_TASKS]

    result = REPORT_GRAPH.invoke({"payload": payload})
    return ReportSubmissionResponse(
        provider=payload.provider,  # type: ignore[arg-type]
        model=get_model_name(payload.provider),
        blocking_issue=result.get("blocking_issue"),
        blocking_reason=result.get("blocking_reason"),
        parsed_summary=result["parsed_summary"],
        results=result["results"],
        attachments=payload.attachments,  # type: ignore[arg-type]
    )
