import { Activity, AlertTriangle, BarChart3, Database, FileText, SlidersHorizontal } from "lucide-react";
import { type FormEvent, useState } from "react";
import { analyzeMatch } from "./api";
import type { AnalysisResult } from "./types";

const buckets: Array<[keyof AnalysisResult["probabilities"], string]> = [
  ["goals_0", "0 球"],
  ["goals_1", "1 球"],
  ["goals_2", "2 球"],
  ["goals_3", "3 球"],
  ["goals_4", "4 球"],
  ["goals_5_plus", "5+ 球"],
];

function asPercent(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

function formatOptional(value: string | number | null | undefined): string {
  if (value === null || value === undefined || value === "") {
    return "未提供";
  }
  return String(value);
}

function confidenceLabel(value: AnalysisResult["confidence"] | string): string {
  return {
    low: "低",
    medium: "中",
    high: "高",
  }[value] ?? value;
}

function statusLabel(value: string): string {
  return {
    completed: "已完成",
  }[value] ?? value;
}

function directionLabel(value: string): string {
  return {
    increase: "提高",
    decrease: "降低",
    reshape: "重塑分布",
  }[value] ?? value;
}

function listOrFallback(items: string[], fallback: string) {
  if (items.length === 0) {
    return <p className="muted">{fallback}</p>;
  }

  return (
    <ul>
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

export function App() {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setLoading(true);
    setError(null);

    try {
      const manualNotes = String(form.get("manual_notes") || "").trim();
      const analysis = await analyzeMatch({
        team_a: String(form.get("team_a") || "").trim(),
        team_b: String(form.get("team_b") || "").trim(),
        match_date: String(form.get("match_date") || ""),
        competition: String(form.get("competition") || "").trim(),
        manual_notes: manualNotes || undefined,
      });
      setResult(analysis);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "分析失敗");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="input-band" aria-labelledby="page-title">
        <div className="intro-copy">
          <p className="eyebrow">本地 MVP</p>
          <h1 id="page-title">世界杯進球數分析 Agent</h1>
          <p>單場賽前分析，輸出 0/1/2/3/4/5+ 總進球概率。</p>
        </div>

        <form onSubmit={onSubmit} className="match-form">
          <label>
            球隊 A
            <input name="team_a" required autoComplete="off" />
          </label>
          <label>
            球隊 B
            <input name="team_b" required autoComplete="off" />
          </label>
          <label>
            比賽日期
            <input name="match_date" required type="date" />
          </label>
          <label>
            賽事
            <input name="competition" required autoComplete="off" />
          </label>
          <label className="notes">
            手動備註
            <textarea name="manual_notes" />
          </label>
          <button type="submit" disabled={loading}>
            <Activity size={18} aria-hidden="true" />
            {loading ? "分析中..." : "開始分析"}
          </button>
        </form>
      </section>

      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      {result ? (
        <section className="result-grid" aria-label="比賽分析結果">
          <div className="summary-panel">
            <div className="panel-heading">
              <BarChart3 size={20} aria-hidden="true" />
              <h2>總進球概率</h2>
            </div>
            <p>{result.summary}</p>
            <div className="meta-row">
              <span className={`confidence confidence-${result.confidence}`}>
                信心等級：{confidenceLabel(result.confidence)}
              </span>
              <span className="status">{statusLabel(result.status)}</span>
            </div>
          </div>

          <div className="probability-panel">
            {buckets.map(([key, label]) => {
              const probability = result.probabilities[key];
              return (
                <div className="probability-row" key={key}>
                  <span>{label}</span>
                  <div
                    className="bar-track"
                    role="meter"
                    aria-label={`${label} 概率`}
                    aria-valuemin={0}
                    aria-valuemax={100}
                    aria-valuenow={Number((probability * 100).toFixed(1))}
                  >
                    <div className="bar-fill" style={{ width: asPercent(probability) }} />
                  </div>
                  <strong>{asPercent(probability)}</strong>
                </div>
              );
            })}
          </div>

          <details open>
            <summary>
              <FileText size={18} aria-hidden="true" />
              關鍵因素
            </summary>
            {listOrFallback(result.key_factors, "沒有回傳關鍵因素。")}
          </details>

          <details>
            <summary>
              <SlidersHorizontal size={18} aria-hidden="true" />
              模型推理
            </summary>
            <div className="reasoning-grid">
              <div className="reasoning-card">
                <h3>比賽資訊</h3>
                <dl>
                  <div>
                    <dt>對戰</dt>
                    <dd>
                      {result.match.team_a} vs {result.match.team_b}
                    </dd>
                  </div>
                  <div>
                    <dt>日期</dt>
                    <dd>{result.match.match_date}</dd>
                  </div>
                  <div>
                    <dt>賽事</dt>
                    <dd>{result.match.competition}</dd>
                  </div>
                  <div>
                    <dt>盤口線</dt>
                    <dd>{formatOptional(result.match.market_line)}</dd>
                  </div>
                  <div>
                    <dt>手動備註</dt>
                    <dd>{formatOptional(result.match.manual_notes)}</dd>
                  </div>
                </dl>
              </div>

              <div className="reasoning-card">
                <h3>基準模型</h3>
                <p className="metric">
                  預期總進球：{result.baseline.expected_total_goals.toFixed(2)}
                </p>
                <p>{result.baseline.explanation}</p>
              </div>
            </div>

            <div className="adjustment-list">
              <h3>調整項目</h3>
              {result.adjustments.length > 0 ? (
                result.adjustments.map((adjustment) => (
                  <article className="adjustment-item" key={`${adjustment.direction}-${adjustment.reason}`}>
                    <div className="adjustment-meta">
                      {directionLabel(adjustment.direction)} · {asPercent(adjustment.magnitude)} · 信心
                      {confidenceLabel(adjustment.confidence)}
                    </div>
                    <p>{adjustment.reason}</p>
                    {adjustment.evidence.length > 0 && (
                      <ul>
                        {adjustment.evidence.map((evidence) => (
                          <li key={evidence}>{evidence}</li>
                        ))}
                      </ul>
                    )}
                  </article>
                ))
              ) : (
                <p className="muted">沒有回傳模型調整項目。</p>
              )}
            </div>
          </details>

          <details>
            <summary>
              <AlertTriangle size={18} aria-hidden="true" />
              風險與資料缺口
            </summary>
            {listOrFallback([...result.risks, ...result.data_gaps], "沒有回傳風險或資料缺口。")}
          </details>

          <details>
            <summary>
              <Database size={18} aria-hidden="true" />
              來源
            </summary>
            {result.sources.length > 0 ? (
              <ul className="source-list">
                {result.sources.map((source) => (
                  <li key={source.url}>
                    <a href={source.url} target="_blank" rel="noreferrer">
                      {source.title}
                    </a>
                    <span>{confidenceLabel(source.confidence)}</span>
                    <p>{source.summary}</p>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="muted">沒有回傳來源。</p>
            )}
          </details>
        </section>
      ) : (
        <section className="empty-state" aria-label="尚未分析">
          <BarChart3 size={22} aria-hidden="true" />
          <p>輸入比賽資訊後，即可生成第一份進球數概率分布。</p>
        </section>
      )}
    </main>
  );
}
