from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, File, Form, UploadFile

from app.core.config import settings
from app.core.state import demo_state
from app.graphs.report_graph import ReportPayload, run_report_graph
from app.graphs.score_graph import run_score_graph
from app.graphs.task_graph import TaskGenerationPayload, run_task_graph
from app.models.schemas import ProviderMeta, SavedFileMeta, TaskItem, VerificationResult
from app.services.file_parser import SavedUpload, save_upload
from app.services.llm_factory import get_model_name, is_provider_configured, resolve_provider


router = APIRouter()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/providers", response_model=List[ProviderMeta])
def providers() -> list[ProviderMeta]:
    return [
        ProviderMeta(
            key="minimax",
            label="MiniMax",
            supports_vision=False,
            default_model=settings.minimax_model,
            configured=is_provider_configured("minimax"),
        ),
        ProviderMeta(
            key="qwen",
            label="Qwen",
            supports_vision=True,
            default_model=settings.qwen_model,
            configured=is_provider_configured("qwen"),
        ),
        ProviderMeta(
            key="mock",
            label="Mock",
            supports_vision=False,
            default_model="mock",
            configured=True,
        ),
    ]


@router.get("/tasks/current")
def current_tasks() -> dict:
    return demo_state.get_tasks() or {}


@router.post("/tasks/generate")
async def generate_tasks(
    provider: str = Form(default=settings.default_provider),
    strategy_file: Optional[UploadFile] = File(default=None),
) -> dict:
    resolved_provider = resolve_provider(provider)
    saved_upload: Optional[SavedUpload] = await save_upload(strategy_file) if strategy_file else None
    response = run_task_graph(
        TaskGenerationPayload(
            provider=resolved_provider,
            strategy_text=saved_upload.extracted_text if saved_upload else None,
            strategy_filename=saved_upload.filename if saved_upload else None,
            image_data_url=saved_upload.data_url if saved_upload else None,
        )
    )
    payload = response.model_dump()
    if saved_upload:
        payload["uploaded_file"] = {
            "filename": saved_upload.filename,
            "path": saved_upload.path,
            "content_type": saved_upload.content_type,
            "size": saved_upload.size,
        }
    demo_state.set_tasks(payload)
    return payload


@router.post("/reports/submit")
async def submit_report(
    provider: str = Form(default=settings.default_provider),
    report_text: str = Form(...),
    attachments: Optional[list[UploadFile]] = File(default=None),
) -> dict:
    resolved_provider = resolve_provider(provider)
    task_payload = demo_state.get_tasks() or {}
    current_tasks = [
        TaskItem.model_validate(item)
        for item in task_payload.get("tasks", [])
    ]

    saved_files = [await save_upload(item) for item in (attachments or [])]
    attachment_meta = [
        SavedFileMeta(
            filename=item.filename,
            path=item.path,
            content_type=item.content_type,
            size=item.size,
        )
        for item in saved_files
    ]
    response = run_report_graph(
        ReportPayload(
            provider=resolved_provider,
            report_text=report_text,
            attachments=[item.model_dump() for item in attachment_meta],
            tasks=current_tasks,
        )
    )
    payload = response.model_dump()
    demo_state.set_report(payload)
    return payload


@router.get("/scoreboard")
def scoreboard() -> dict:
    latest_report = demo_state.get_report()
    if latest_report and latest_report.get("results"):
        report_results = latest_report["results"]
    else:
        report_results = [
            {
                "task_name": "撰写关键岗位专项招聘计划与“AI原生高潜新人”通道规则初稿",
                "status": "completed",
                "evidence_verified": True,
                "quality_level": "excellent",
                "feedback": "",
                "next_action": None,
                "task_type": "strategic",
            },
            {
                "task_name": "约谈科锐国际等头部猎头机构，启动 AI 岗位专属合作",
                "status": "delayed",
                "evidence_verified": False,
                "quality_level": "substandard",
                "feedback": "",
                "next_action": "确认科锐国际猎头总监拜访事宜。",
                "task_type": "strategic",
            },
            {
                "task_name": "主持 3 名常规运营岗候选人的终面",
                "status": "completed",
                "evidence_verified": True,
                "quality_level": "standard",
                "feedback": "",
                "next_action": None,
                "task_type": "routine",
            },
        ]

    response = run_score_graph(
        [VerificationResult.model_validate(item) for item in report_results]
    )
    payload = response.model_dump()
    demo_state.set_scoreboard(payload)
    return payload
