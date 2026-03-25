from __future__ import annotations

from typing import Any, Dict, List, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from app.data.demo_seed import BASELINE_LEADERBOARD, SCORING_RULES
from app.models.schemas import LeaderboardEntry, ScoreboardResponse, TaskScore, VerificationResult


class ScorePayload(BaseModel):
    results: list[VerificationResult]


class ScoreGraphState(TypedDict, total=False):
    payload: ScorePayload
    task_scores: list[TaskScore]
    leaderboard: list[LeaderboardEntry]


def calculate_scores(state: ScoreGraphState) -> Dict[str, Any]:
    payload = state["payload"]
    baseline = SCORING_RULES["baseline_score"]
    weights = SCORING_RULES["weights"]
    strategy_map = SCORING_RULES["strategy_factors"]
    quality_map = SCORING_RULES["quality_factors"]
    time_map = SCORING_RULES["timeliness_factors"]

    task_scores: list[TaskScore] = []
    total = 0

    for result in payload.results:
        strategy_factor = strategy_map[result.task_type]
        quality_factor = quality_map[result.quality_level]
        timeliness_factor = time_map["on_time"] if result.status == "completed" else time_map["late"]
        score = int(
            baseline
            * (
                (strategy_factor * weights["strategy_weight"])
                + (quality_factor * weights["quality_weight"])
                + (timeliness_factor * weights["timeliness_weight"])
            ) 
        )
        if result.status in {"blocked", "delayed", "pending"}:
            score = 0

        diagnosis = {
            "excellent": "战略突破型",
            "standard": "基础执行型",
            "substandard": "质量瑕疵预警",
        }[result.quality_level]

        task_scores.append(
            TaskScore(
                task_name=result.task_name,
                value_score=score,
                strategy_factor=strategy_factor,
                quality_factor=quality_factor,
                timeliness_factor=timeliness_factor if score else 0.0,
                diagnosis=diagnosis,
            )
        )
        total += score

    leaderboard_source = [
        {
            "employee_name": "李明",
            "role": "招聘经理",
            "total_score": total,
            "diagnosis_tag": "战略突破型" if total >= 200 else "基础执行型",
            "highlights": (
                "提交《专项招聘计划》且质量优秀，战略任务贡献最高；"
                "延期任务未计分，日常面试凭证决定是否通过校验。"
            ),
        },
        *BASELINE_LEADERBOARD,
    ]
    leaderboard_source.sort(key=lambda item: item["total_score"], reverse=True)
    leaderboard = [
        LeaderboardEntry(rank=index + 1, **item)
        for index, item in enumerate(leaderboard_source)
    ]
    return {"task_scores": task_scores, "leaderboard": leaderboard}


def build_graph():
    graph = StateGraph(ScoreGraphState)
    graph.add_node("calculate_scores", calculate_scores)
    graph.add_edge(START, "calculate_scores")
    graph.add_edge("calculate_scores", END)
    return graph.compile()


SCORE_GRAPH = build_graph()


def run_score_graph(results: list[VerificationResult]) -> ScoreboardResponse:
    result = SCORE_GRAPH.invoke({"payload": ScorePayload(results=results)})
    return ScoreboardResponse(
        rules=SCORING_RULES,
        task_scores=result["task_scores"],
        leaderboard=result["leaderboard"],
    )

