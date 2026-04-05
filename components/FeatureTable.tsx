"use client";

import { useMemo, useState } from "react";
import { FeatureMetric } from "@/lib/types";
import { formatSession, getStatus } from "@/lib/utils";

export function FeatureTable({ data, onSelectFeature, onFlag }: { data: FeatureMetric[]; onSelectFeature: (featureName: string) => void; onFlag: (featureName: string) => void; }) {
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("All");

  const filtered = useMemo(() => data.filter((feature) => {
    const featureStatus = getStatus(feature.totalUses);
    return feature.name.toLowerCase().includes(query.toLowerCase()) && (status === "All" || featureStatus === status);
  }), [data, query, status]);

  return (
    <div className="panel page-enter">
      <div className="panel-heading split">
        <div><h3>Feature Explorer</h3><p>Monitor adoption, health, and removal candidates</p></div>
        <div className="toolbar">
          <input className="search-input" placeholder="Search features" value={query} onChange={(event) => setQuery(event.target.value)} />
          <select className="tenant-select" value={status} onChange={(event) => setStatus(event.target.value)}>
            <option>All</option><option>Active</option><option>Underused</option><option>Dead</option>
          </select>
        </div>
      </div>
      <div className="table-shell">
        <table>
          <thead><tr><th>Feature Name</th><th>Total Uses</th><th>Unique Users</th><th>Avg Session Time</th><th>Last Used</th><th>Status</th><th /></tr></thead>
          <tbody>
            {filtered.map((feature) => {
              const featureStatus = getStatus(feature.totalUses);
              return (
                <tr key={feature.name} onClick={() => onSelectFeature(feature.name)} className="clickable-row">
                  <td>{feature.name}</td>
                  <td>{feature.totalUses}</td>
                  <td>{feature.uniqueUsers}</td>
                  <td>{formatSession(feature.avgSessionTime)}</td>
                  <td>{feature.lastUsed}</td>
                  <td><span className={`status-badge status-${featureStatus.toLowerCase()}`}>{featureStatus}</span></td>
                  <td>
                    {featureStatus === "Dead" && (
                      <button className="ghost-button warn" onClick={(event) => { event.stopPropagation(); onFlag(feature.name); }}>
                        Flag for removal
                      </button>
                    )}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
