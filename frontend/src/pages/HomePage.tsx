import { Link } from "react-router-dom";

const cards = [
  {
    title: "战略导入与日任务生成",
    description:
      "上传战略文件后，按年-季-月-日链路拆解，并输出招聘经理今日任务表。",
    to: "/task-generation",
  },
  {
    title: "自然语言复盘与智能验证",
    description:
      "输入自然语言复盘，补充证明材料，系统自动做任务映射与附件核验。",
    to: "/report-verify",
  },
  {
    title: "多因子算分价值看板",
    description:
      "根据战略系数、质量系数、按时系数自动结算单日价值得分并给出榜单。",
    to: "/scoreboard",
  },
];

export function HomePage() {
  return (
    <section className="hero-grid">
      <div className="hero-panel">
        <p className="eyebrow">Recruitment Manager Workflow</p>
        <h2>前后端分离的智能体平台演示</h2>
        <p className="hero-copy">
          后端基于 FastAPI + LangGraph，接入 MiniMax / Qwen；前端使用 React
          独立页面呈现任务生成、复盘校验、价值看板三条业务流。
        </p>
      </div>
      <div className="card-grid">
        {cards.map((card) => (
          <article key={card.to} className="feature-card">
            <h3>{card.title}</h3>
            <p>{card.description}</p>
            <Link to={card.to} className="text-link">
              进入页面
            </Link>
          </article>
        ))}
      </div>
    </section>
  );
}

