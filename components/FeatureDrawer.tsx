"use client";

import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { FeatureMetric } from "@/lib/types";
import { formatSession, getStatus } from "@/lib/utils";

export function FeatureDrawer({ feature, onClose }: { feature?: FeatureMetric; onClose: () => void; }) {
  if (!feature) return null;
  const data = feature.trend.map((value, index) => ({ day: `D${index + 1}`, value }));

  return (
    <>
      <button className="drawer-backdrop show" onClick={onClose} aria-label="Close drawer" />
      <aside className="feature-drawer open">
        <div className="drawer-head"><div><span className="eyebrow">Feature Detail</span><h3>{feature.name}</h3></div><button className="icon-button" onClick={onClose}>x</button></div>
        <div className="drawer-stat-grid">
          <div className="mini-stat"><span>Total Uses</span><strong>{feature.totalUses}</strong></div>
          <div className="mini-stat"><span>Unique Users</span><strong>{feature.uniqueUsers}</strong></div>
          <div className="mini-stat"><span>Avg Session</span><strong>{formatSession(feature.avgSessionTime)}</strong></div>
          <div className="mini-stat"><span>Status</span><strong>{getStatus(feature.totalUses)}</strong></div>
        </div>
        <div className="drawer-section">
          <h4>Usage trend</h4>
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={data}>
              <defs><linearGradient id="drawerTrend" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#7F77DD" stopOpacity={0.58} /><stop offset="100%" stopColor="#7F77DD" stopOpacity={0.08} /></linearGradient></defs>
              <CartesianGrid vertical={false} stroke="var(--border)" />
              <XAxis dataKey="day" tickLine={false} axisLine={false} />
              <YAxis tickLine={false} axisLine={false} />
              <Tooltip />
              <Area dataKey="value" stroke="#7F77DD" fill="url(#drawerTrend)" animationDuration={900} />
            </AreaChart>
          </ResponsiveContainer>
        </div>
        <div className="drawer-section"><h4>Top user segments</h4><div className="pill-row">{feature.segments.map((segment) => <span key={segment} className="filter-pill">{segment}</span>)}</div></div>
        <div className="drawer-section ai-card severity-info"><div className="card-icon">AI</div><div><h4>AI Insight</h4><p>{feature.name} usage is {feature.totalUses > 100 ? "healthy" : "lagging"} with strongest traction in {feature.segments[0]}. Consider targeted nudges before the next release cycle.</p></div></div>
      </aside>
    </>
  );
}
