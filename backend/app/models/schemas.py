from __future__ import annotations

from typing import List, Literal, Optional

from pydantic import BaseModel, Field


ProviderName = Literal["minimax", "qwen", "mock"]
TaskType = Literal["strategic", "routine"]
TaskStatus = Literal["completed", "blocked", "delayed", "pending"]
QualityLevel = Literal["excellent", "standard", "substandard"]


class ProviderMeta(BaseModel):
    key: ProviderName
    label: str
    supports_vision: bool
    default_model: str
    configured: bool


class SavedFileMeta(BaseModel):
    filename: str
    path: str
    content_type: str
    size: int


class TaskItem(BaseModel):
    parent_goal: str
    task_name: str
    execution_date: str
    acceptance_criteria: str
    task_type: TaskType


class TaskGenerationResponse(BaseModel):
    provider: ProviderName
    model: str
    source_mode: str
    strategy_summary: str
    tasks: List[TaskItem]


class VerificationResult(BaseModel):
    task_name: str
    status: TaskStatus
    evidence_verified: bool
    quality_level: QualityLevel
    feedback: str
    next_action: Optional[str] = None
    task_type: TaskType


class ReportSubmissionResponse(BaseModel):
    provider: ProviderName
    model: str
    blocking_issue: Optional[str] = None
    blocking_reason: Optional[str] = None
    parsed_summary: str
    results: List[VerificationResult]
    attachments: List[SavedFileMeta]


class TaskScore(BaseModel):
    task_name: str
    value_score: int
    strategy_factor: float
    quality_factor: float
    timeliness_factor: float
    diagnosis: str


class LeaderboardEntry(BaseModel):
    rank: int
    employee_name: str
    role: str
    total_score: int
    diagnosis_tag: str
    highlights: str


class ScoreboardResponse(BaseModel):
    rules: dict
    task_scores: List[TaskScore]
    leaderboard: List[LeaderboardEntry]

