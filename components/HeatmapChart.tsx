"use client";

import { Bar, BarChart, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { FeatureMetric } from "@/lib/types";

const getColor = (value: number, max: number) => {
  const ratio = value / max;
  if (ratio > 0.8) return "#7F77DD";
  if (ratio > 0.55) return "#9b94ea";
  if (ratio > 0.3) return "#c6c3f4";
  return "#d9dbe6";
};

export function HeatmapChart({ data }: { data: FeatureMetric[] }) {
  const sorted = [...data].sort((a, b) => b.totalUses - a.totalUses);
  const max = sorted[0]?.totalUses ?? 1;

  return (
    <div className="panel chart-panel page-enter">
      <div className="panel-heading"><div><h3>Feature Heatmap</h3><p>Usage intensity by feature</p></div></div>
      <div className="chart-wrap">
        <ResponsiveContainer width="100%" height={340}>
          <BarChart data={sorted} layout="vertical" margin={{ left: 12, right: 12 }}>
            <XAxis type="number" hide />
            <YAxis type="category" dataKey="name" width={132} tickLine={false} axisLine={false} />
            <Tooltip cursor={{ fill: "rgba(127, 119, 221, 0.08)" }} />
            <Bar dataKey="totalUses" radius={[0, 12, 12, 0]} animationDuration={900}>
              {sorted.map((item) => <Cell key={item.name} fill={getColor(item.totalUses, max)} />)}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
