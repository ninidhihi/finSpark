"use client";

import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

export function TenantComparison({ data }: { data: { tenant: string; usage: number }[] }) {
  return (
    <div className="panel chart-panel page-enter">
      <div className="panel-heading"><div><h3>Tenant Comparison</h3><p>Feature usage across Bank A, Bank B, and Bank C</p></div></div>
      <div className="chart-wrap">
        <ResponsiveContainer width="100%" height={320}>
          <BarChart data={data}>
            <CartesianGrid vertical={false} stroke="var(--border)" />
            <XAxis dataKey="tenant" tickLine={false} axisLine={false} />
            <YAxis tickLine={false} axisLine={false} />
            <Tooltip />
            <Bar dataKey="usage" fill="#1D9E75" radius={[10, 10, 0, 0]} animationDuration={950} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
