"use client";

import { Funnel, FunnelChart as RechartsFunnelChart, LabelList, ResponsiveContainer, Tooltip } from "recharts";

export function FunnelVisualization({ data, title = "User Journey Funnel", subtitle = "Step progression and drop-off" }: { data: { step: string; value: number; dropOff: number }[]; title?: string; subtitle?: string; }) {
  return (
    <div className="panel chart-panel page-enter">
      <div className="panel-heading"><div><h3>{title}</h3><p>{subtitle}</p></div></div>
      <div className="chart-wrap">
        <ResponsiveContainer width="100%" height={340}>
          <RechartsFunnelChart>
            <Tooltip />
            <Funnel dataKey="value" data={data} isAnimationActive>
              <LabelList position="right" dataKey="step" stroke="none" fill="var(--text)" />
              <LabelList position="left" dataKey="dropOff" formatter={(value: number) => value ? `${value}%` : "Done"} stroke="none" fill="var(--muted)" />
            </Funnel>
          </RechartsFunnelChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
