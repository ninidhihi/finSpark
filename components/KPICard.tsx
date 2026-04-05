"use client";

import { useEffect, useState } from "react";
import { formatNumber } from "@/lib/utils";

export function KPICard({
  label,
  value,
  suffix = "",
  accent = "var(--primary)",
  eyebrow,
  detail,
  bars
}: {
  label: string;
  value: number;
  suffix?: string;
  accent?: string;
  eyebrow: string;
  detail: string;
  bars: number[];
}) {
  const [displayValue, setDisplayValue] = useState(0);

  useEffect(() => {
    let frame = 0;
    const duration = 900;
    const start = performance.now();
    const tick = (now: number) => {
      const progress = Math.min((now - start) / duration, 1);
      setDisplayValue(Math.round(value * (1 - Math.pow(1 - progress, 3))));
      if (progress < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, [value]);

  return (
    <article className="kpi-card page-enter" style={{ ["--card-accent" as string]: accent }}>
      <div className="kpi-sheen" />
      <div className="kpi-head">
        <div>
          <div className="kpi-eyebrow">{eyebrow}</div>
          <div className="kpi-label">{label}</div>
        </div>
        <div className="kpi-chip">Live</div>
      </div>
      <div className="kpi-center">
        <div className="kpi-value">
          {formatNumber(displayValue)}
          {suffix}
        </div>
        <div className="kpi-graph" aria-hidden="true">
          {bars.map((bar, index) => (
            <span key={index} style={{ height: `${bar}%` }} />
          ))}
        </div>
      </div>
      <div className="kpi-foot">{detail}</div>
    </article>
  );
}
