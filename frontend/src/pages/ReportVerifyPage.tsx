import { useState } from "react";
import { submitReport } from "../api/client";
import type { ReportSubmissionResponse } from "../types/api";
import { StatusBadge } from "../components/StatusBadge";

const defaultReport =
  "今天下午把AI原生高潜新人的招聘计划初稿赶出来了，文档放在附件了。科锐国际的猎头总监临时有事改期到下周二了。另外今天3个运营的终面都面完了，评价表我也一起传附件里了。";

export function ReportVerifyPage() {
  const [provider, setProvider] = useState("minimax");
  const [reportText, setReportText] = useState(defaultReport);
  const [files, setFiles] = useState<File[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [data, setData] = useState<ReportSubmissionResponse | null>(null);

  async function handleSubmit() {
    try {
      setLoading(true);
      setError(null);
      const response = await submitReport(provider, reportText, files);
      setData(response);
    } catch (submitError) {
      setError(submitError instanceof Error ? submitError.message : "提交失败");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="page-grid">
      <div className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Page 02</p>
            <h2>自然语言一键汇报与智能验证</h2>
          </div>
          <StatusBadge tone="neutral">附件核验</StatusBadge>
        </div>
        <div className="form-grid">
          <label className="field">
            <span>模型提供方</span>
            <select value={provider} onChange={(event) => setProvider(event.target.value)}>
              <option value="minimax">MiniMax</option>
              <option value="qwen">Qwen</option>
              <option value="mock">Mock</option>
            </select>
          </label>
          <label className="field">
            <span>多附件上传</span>
            <input
              type="file"
              multiple
              onChange={(event) => setFiles(Array.from(event.target.files ?? []))}
            />
          </label>
        </div>
        <label className="field">
          <span>自然语言汇报</span>
          <textarea
            rows={8}
            value={reportText}
            onChange={(event) => setReportText(event.target.value)}
          />
        </label>
        <button className="primary-button" onClick={handleSubmit} disabled={loading}>
          {loading ? "提交中..." : "提交今日复盘"}
        </button>
        {error ? <p className="alert danger">{error}</p> : null}
      </div>

      <div className="panel">
        <div className="panel-header">
          <div>
            <p className="eyebrow">Output</p>
            <h2>AI 校验结果</h2>
          </div>
          {/* {data?.blocking_issue ? (
            <StatusBadge tone="danger">阻断</StatusBadge>
          ) : (
            <StatusBadge tone="ok">通过</StatusBadge>
          )} */}
        </div>
        <p className="summary-text">{data?.parsed_summary ?? "系统将在这里显示结构化复盘结果。"}</p>
        {data?.blocking_issue ? (
          <div className="alert danger large">
            <strong>{data.blocking_issue}</strong>
            <p>{data.blocking_reason}</p>
          </div>
        ) : null}
        <div className="result-stack">
          {data?.results.map((item) => (
            <article key={item.task_name} className="result-card">
              <div className="result-header">
                <h3>{item.task_name}</h3>
                <StatusBadge
                  tone={
                    item.status === "completed"
                      ? "ok"
                      : item.status === "delayed"
                        ? "warn"
                        : item.status === "blocked"
                          ? "danger"
                          : "neutral"
                  }
                >
                  {item.status}
                </StatusBadge>
              </div>
              <p>{item.feedback}</p>
              {item.next_action ? <p className="hint">{item.next_action}</p> : null}
            </article>
          )) ?? <p className="empty-cell">暂无结果</p>}
        </div>
      </div>
    </section>
  );
}

