"use client";

import { DragEvent, useState } from "react";
import { FunnelVisualization } from "@/components/FunnelVisualization";
import { PageSkeleton } from "@/components/PageSkeleton";
import { usePageReady } from "@/components/usePageReady";
import { useAppContext } from "@/components/AppContext";
import { downloadFunnelPng } from "@/lib/export";
import { defaultFunnelSteps, getFunnelData } from "@/lib/utils";

const palette = [
  "Login",
  "Dashboard View",
  "Loan Apply",
  "Document Upload",
  "Submit",
  "Approval",
  "KYC Verification",
  "Fund Transfer",
  "Support Chat"
];

export default function FunnelsPage() {
  const { tenantId, pushToast } = useAppContext();
  const ready = usePageReady();
  const [steps, setSteps] = useState(defaultFunnelSteps);
  const [dragIndex, setDragIndex] = useState<number | null>(null);
  if (!ready) return <PageSkeleton />;

  const funnelData = getFunnelData(tenantId, steps);

  const reorder = (from: number, to: number) => {
    const next = [...steps];
    const [item] = next.splice(from, 1);
    next.splice(to, 0, item);
    setSteps(next);
  };

  const handleDrop = (event: DragEvent<HTMLDivElement>, index: number) => {
    event.preventDefault();
    if (dragIndex === null) return;
    reorder(dragIndex, index);
    setDragIndex(null);
  };

  return (
    <div className="builder-shell page-enter">
      <div className="field-card">
        <div className="panel-heading"><div><h3>Step Palette</h3><p>Drag from the catalog or reorder your funnel live.</p></div></div>
        <div className="step-palette">
          {palette.map((item) => (
            <button key={item} className="step-chip" onClick={() => !steps.includes(item) && setSteps((current) => [...current, item])}>
              {item}
            </button>
          ))}
        </div>
      </div>

      <div className="stack-lg">
        <div className="field-card">
          <div className="panel-heading split">
            <div><h3>Live Funnel Builder</h3><p>Drop-off percentages update as soon as step order changes.</p></div>
            <button className="primary-button" onClick={() => { downloadFunnelPng(funnelData); pushToast("Funnel exported"); }}>Export funnel as PNG</button>
          </div>
          <div className="step-list">
            {steps.map((step, index) => (
              <div
                key={step}
                className="sortable-step"
                draggable
                onDragStart={() => setDragIndex(index)}
                onDragOver={(event) => event.preventDefault()}
                onDrop={(event) => handleDrop(event, index)}
              >
                <strong>{step}</strong>
                <span>{funnelData[index]?.dropOff ? `${funnelData[index].dropOff}% drop-off next` : "Completed"}</span>
              </div>
            ))}
          </div>
        </div>
        <FunnelVisualization data={funnelData} title="Custom Funnel Preview" subtitle="Animated preview of the configured journey" />
      </div>
    </div>
  );
}
