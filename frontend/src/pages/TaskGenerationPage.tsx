import { useEffect, useState } from "react";
import { fetchProviders, generateTasks } from "../api/client";
import type { ProviderMeta, TaskGenerationResponse } from "../types/api";
import { StatusBadge } from "../components/StatusBadge";

export function TaskGenerationPage() {
  const [providers, setProviders] = useState<ProviderMeta[]>([]);
  const [provider, setProvider] = useState("minimax");
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<TaskGenerationResponse | null>(null);

  useEffect(() => {
    fetchProviders()
      .then((items) => {
        setProviders(items);
        const configured = items.find((item) => item.configured);
        if (configured) {
          setProvider(configured.key);
        }
      })
      .catch(() => setError("无法获取模型配置。"));
  }, []);

  async function handleSubmit() {
    try {
      setLoading(true);
      setError(null);
      const response = await generateTasks(provider, file);
      setData(response);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "生成失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="page-grid">
      <div className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Page 01</p>
            <h2>战略导入与日任务生成</h2>
          </div>
          <StatusBadge tone="neutral">LangGraph 工作流</StatusBadge>
        </div>
        <div className="form-grid">
          <label className="field">
            <span>模型提供方</span>
            <select value={provider} onChange={(event) => setProvider(event.target.value)}>
              {providers.map((item) => (
                <option key={item.key} value={item.key}>
                  {item.label}
                  {item.supports_vision ? " · 支持图片" : " · 文本模式"}
                </option>
              ))}
            </select>
          </label>
          <label className="field">
            <span>战略文件</span>
            <input
              type="file"
              accept=".txt,.md,.docx,.jpg,.jpeg,.png"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
            />
          </label>
        </div>
        <button className="primary-button" onClick={handleSubmit} disabled={loading}>
          {loading ? "生成中..." : "AI 智能拆解并生成今日任务"}
        </button>
        <p className="hint">
          `Qwen` 可直接理解图片；`MiniMax` 在上传图片时会回退到内置战略样例，确保 demo
          连续可演示。
        </p>
        {error ? <p className="alert danger">{error}</p> : null}
      </div>

      <div className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Output</p>
            <h2>李明 - 待办任务表</h2>
          </div>
          {data ? <StatusBadge tone="ok">{data.source_mode}</StatusBadge> : null}
        </div>
        <p className="summary-text">
          {data?.strategy_summary ?? "生成后将在这里展示拆解摘要与标准化任务表。"}
        </p>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>父目标</th>
                <th>日任务名称</th>
                <th>执行日期</th>
                <th>日验收标准</th>
              </tr>
            </thead>
            <tbody>
              {data?.tasks.map((task) => (
                <tr key={task.task_name}>
                  <td>{task.parent_goal}</td>
                  <td>{task.task_name}</td>
                  <td>{task.execution_date}</td>
                  <td>{task.acceptance_criteria}</td>
                </tr>
              )) ?? (
                <tr>
                  <td colSpan={4} className="empty-cell">
                    暂无数据
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}

