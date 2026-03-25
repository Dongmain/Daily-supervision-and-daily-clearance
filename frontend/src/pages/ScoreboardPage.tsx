import { useEffect, useState } from "react";
import { fetchScoreboard } from "../api/client";
import type { ScoreboardResponse } from "../types/api";
import { StatusBadge } from "../components/StatusBadge";

export function ScoreboardPage() {
  const [data, setData] = useState<ScoreboardResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function loadData() {
    try {
      setLoading(true);
      setError(null);
      const response = await fetchScoreboard();
      setData(response);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadData();
  }, []);

  return (
    <section className="page-grid">
      <div className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Page 03</p>
            <h2>多因子算分模型看板</h2>
          </div>
          <StatusBadge tone="neutral">自动结算</StatusBadge>
        </div>
        <button className="secondary-button" onClick={loadData} disabled={loading}>
          {loading ? "刷新中..." : "刷新榜单"}
        </button>
        {error ? <p className="alert danger">{error}</p> : null}
        <div className="rules-panel">
          <h3>当前核算规则：后台职能类岗位（HR 中心）</h3>
          <p>
            战略相关度权重：{Math.round((data?.rules.weights.strategy_weight ?? 0.4) * 100)}%
            ，一级战略系数 {data?.rules.strategy_factors.strategic ?? 1.5} / 常规日常系数{" "}
            {data?.rules.strategy_factors.routine ?? 0.5}
          </p>
          <p>
            输出质量权重：{Math.round((data?.rules.weights.quality_weight ?? 0.3) * 100)}%
            ，极优 {data?.rules.quality_factors.excellent ?? 1.2} / 标准{" "}
            {data?.rules.quality_factors.standard ?? 1.0} / 瑕疵{" "}
            {data?.rules.quality_factors.substandard ?? 0.5}
          </p>
          <p>
            按时交付权重：{Math.round((data?.rules.weights.timeliness_weight ?? 0.3) * 100)}%
            ，按时 {data?.rules.timeliness_factors.on_time ?? 1.0} / 延误{" "}
            {data?.rules.timeliness_factors.late ?? 0.0}
          </p>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>任务</th>
                <th>得分</th>
                <th>战略系数</th>
                <th>质量系数</th>
                <th>按时系数</th>
                <th>AI 标签</th>
              </tr>
            </thead>
            <tbody>
              {data?.task_scores.map((task) => (
                <tr key={task.task_name}>
                  <td>{task.task_name}</td>
                  <td>{task.value_score}</td>
                  <td>{task.strategy_factor}</td>
                  <td>{task.quality_factor}</td>
                  <td>{task.timeliness_factor}</td>
                  <td>{task.diagnosis}</td>
                </tr>
              )) ?? (
                <tr>
                  <td colSpan={6} className="empty-cell">
                    暂无数据
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Ranking</p>
            <h2>HR 中心当日价值排位表</h2>
          </div>
        </div>
        <div className="leaderboard">
          {data?.leaderboard.map((item) => (
            <article key={item.employee_name} className="leader-card">
              <div className="leader-rank">{item.rank}</div>
              <div>
                <h3>
                  {item.employee_name} · {item.role}
                </h3>
                <p className="leader-score">{item.total_score} 分</p>
                <p>{item.highlights}</p>
              </div>
              <StatusBadge tone={item.rank === 1 ? "ok" : "warn"}>{item.diagnosis_tag}</StatusBadge>
            </article>
          )) ?? <p className="empty-cell">暂无榜单</p>}
        </div>
      </div>
    </section>
  );
}

