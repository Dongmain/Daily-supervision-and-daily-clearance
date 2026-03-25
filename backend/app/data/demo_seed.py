from __future__ import annotations

from datetime import date


TODAY = date.today().isoformat()

STRATEGY_DEMO_TEXT = """
2026年战略解码一级行动计划（组织人才梯队建设）
岗位：招聘经理
战略 1.4：解决关键岗位缺口、提高人才密度
年度任务：制定专项招聘计划，启动猎头合作，开辟 AI 原生高潜新人通道。
当前时间为 Q1 季末，需要补齐渠道拓荒与规则建档。
3 月底前需输出可落地的招聘计划雏形，并与头部猎头建立初步合作意向。
""".strip()

RECRUITER_DAILY_DUTIES = [
    "简历筛查与沟通：负责各部门常规岗位的简历筛选，指导招聘专员进行电话邀约。",
    "面试与评估：主持关键技术/运营岗位的复试与终面，面试结束后需在当日提交规范的《面试评价表》。",
    "薪酬谈判：负责拟录用人员的背景调查对接、薪酬谈判与 Offer 审批流发起。",
    "日常数据复盘：输出招聘漏斗数据盘点。",
]

DEFAULT_TASKS = [
    {
        "parent_goal": "[战略 1.4] 解决关键岗位缺口、提高人才密度",
        "task_name": "撰写关键岗位专项招聘计划与“AI原生高潜新人”通道规则初稿",
        "execution_date": TODAY,
        "acceptance_criteria": "提交《专项招聘计划V1.0》相关文档",
        "task_type": "strategic",
    },
    {
        "parent_goal": "[战略 1.4] 解决关键岗位缺口、提高人才密度",
        "task_name": "约谈科锐国际等头部猎头机构，启动 AI 岗位专属合作",
        "execution_date": TODAY,
        "acceptance_criteria": "需文字反馈渠道对接人及合作意向结论",
        "task_type": "strategic",
    },
    {
        "parent_goal": "[日常职责] 招聘面试与评估",
        "task_name": "主持 3 名常规运营岗候选人的终面",
        "execution_date": TODAY,
        "acceptance_criteria": "提交面试评价表",
        "task_type": "routine",
    },
]

SCORING_RULES = {
    "baseline_score": 100,
    "weights": {
        "strategy_weight": 0.4,
        "quality_weight": 0.3,
        "timeliness_weight": 0.3,
    },
    "strategy_factors": {
        "strategic": 1.5,
        "routine": 0.5,
    },
    "quality_factors": {
        "excellent": 1.2,
        "standard": 1.0,
        "substandard": 0.5,
    },
    "timeliness_factors": {
        "on_time": 1.0,
        "late": 0.0,
    },
}

BASELINE_LEADERBOARD = [
    {
        "employee_name": "王华",
        "role": "招聘专员",
        "total_score": 160,
        "diagnosis_tag": "基础执行型",
        "highlights": "按时完成 2 项日常工作（简历初筛、电话邀约），质量标准，两项累计 160 分。",
    },
    {
        "employee_name": "刘丽",
        "role": "培训专员",
        "total_score": 145,
        "diagnosis_tag": "质量瑕疵预警",
        "highlights": "按时完成日常培训组织，但《培训复盘》内容空泛，质量系数衰减。",
    },
]

