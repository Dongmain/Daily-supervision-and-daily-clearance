from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from app.data.demo_seed import DEFAULT_TASKS, RECRUITER_DAILY_DUTIES, STRATEGY_DEMO_TEXT
from app.models.schemas import TaskGenerationResponse, TaskItem
from app.services.llm_factory import (
    get_model_name,
    invoke_structured_json,
    invoke_vision_text,
)


class TaskGenerationPayload(BaseModel):
    provider: str
    strategy_text: Optional[str] = None
    strategy_filename: Optional[str] = None
    image_data_url: Optional[str] = None


class GeneratedTasks(BaseModel):
    strategy_summary: str
    tasks: List[TaskItem]


class TaskGraphState(TypedDict, total=False):
    payload: TaskGenerationPayload
    strategy_context: str
    source_mode: str
    strategy_summary: str
    tasks: List[TaskItem]


TASK_SYSTEM_PROMPT = """
你是一名企业战略到日任务拆解助手。
请基于招聘经理岗位，把年度战略拆解为今天的最小执行单元。
输出必须严格包含 3 条任务，其中 2 条为 strategic，1 条为 routine。
任务字段必须包含：parent_goal、task_name、execution_date、acceptance_criteria、task_type。
execution_date 使用 ISO 日期格式。
""".strip()


def ingest_strategy(state: TaskGraphState) -> Dict[str, Any]:
    payload = state["payload"]
    today = date.today().isoformat()

    if payload.strategy_text:
        return {
            "strategy_context": payload.strategy_text,
            "source_mode": "uploaded-text",
            "strategy_summary": f"已读取上传的战略材料，并按 {today} 的日期上下文进行拆解。",
        }

    if payload.image_data_url and payload.provider == "qwen":
        vision_summary = invoke_vision_text(
            provider="qwen",
            system_prompt="你是一名企业战略文件 OCR 与摘要助手。",
            user_prompt=(
                "请识别这张战略文件图片中的关键信息，重点提取岗位、战略编号、年度任务、季度要求、月度要求。"
            ),
            image_data_url=payload.image_data_url,
            fallback_text=STRATEGY_DEMO_TEXT,
        )
        return {
            "strategy_context": vision_summary,
            "source_mode": "uploaded-image-ocr",
            "strategy_summary": "已通过 Qwen 图像理解提取战略重点，并进入任务拆解。",
        }

    return {
        "strategy_context": STRATEGY_DEMO_TEXT,
        "source_mode": "demo-preset",
        "strategy_summary": "未获得可直接解析的文字材料，已切换到内置招聘经理战略样例。",
    }


def generate_tasks(state: TaskGraphState) -> Dict[str, Any]:
    payload = state["payload"]
    fallback_payload = {
        "strategy_summary": state["strategy_summary"],
        "tasks": DEFAULT_TASKS,
    }
    duties_text = "\n".join(f"- {item}" for item in RECRUITER_DAILY_DUTIES)
    user_prompt = f"""
今日日期：{date.today().isoformat()}
岗位常规职责：
{duties_text}

战略材料：
{state["strategy_context"]}

请直接生成今日任务表。
""".strip()

    generated = invoke_structured_json(
        provider=payload.provider,
        schema=GeneratedTasks,
        system_prompt=TASK_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        fallback_payload=fallback_payload,
    )
    return {
        "strategy_summary": generated.strategy_summary,
        "tasks": generated.tasks,
    }


def build_graph():
    graph = StateGraph(TaskGraphState)
    graph.add_node("ingest_strategy", ingest_strategy)
    graph.add_node("generate_tasks", generate_tasks)
    graph.add_edge(START, "ingest_strategy")
    graph.add_edge("ingest_strategy", "generate_tasks")
    graph.add_edge("generate_tasks", END)
    return graph.compile()


TASK_GRAPH = build_graph()


def run_task_graph(payload: TaskGenerationPayload) -> TaskGenerationResponse:
    result = TASK_GRAPH.invoke({"payload": payload})
    return TaskGenerationResponse(
        provider=payload.provider,  # type: ignore[arg-type]
        model=get_model_name(payload.provider),
        source_mode=result["source_mode"],
        strategy_summary=result["strategy_summary"],
        tasks=result["tasks"],
    )
