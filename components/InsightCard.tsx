"use client";

import { Insight } from "@/lib/types";

const severityLabel: Record<Insight["severity"], string> = { info: "Info", warning: "Warning", critical: "Critical" };

export function InsightCard({ insight }: { insight: Insight }) {
  return (
    <article className={`ai-card severity-${insight.severity} page-enter`}>
      <div className="card-icon">{insight.icon === "warning" ? "!" : insight.icon === "trend" ? "↗" : "?"}</div>
      <div className="stack-sm">
        <div className="insight-head"><h3>{insight.title}</h3><span className={`severity-badge ${insight.severity}`}>{severityLabel[insight.severity]}</span></div>
        <p>{insight.description}</p>
        <button className="primary-button subtle">View Details</button>
      </div>
    </article>
  );
}
