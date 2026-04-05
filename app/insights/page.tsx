"use client";

import { useState } from "react";
import { InsightCard } from "@/components/InsightCard";
import { PageSkeleton } from "@/components/PageSkeleton";
import { usePageReady } from "@/components/usePageReady";
import { useAppContext } from "@/components/AppContext";
import { getInsightSet } from "@/lib/utils";

export default function InsightsPage() {
  const { tenantId, pushToast } = useAppContext();
  const ready = usePageReady();
  const [refreshKey, setRefreshKey] = useState(0);
  if (!ready) return <PageSkeleton />;

  const cards = getInsightSet(tenantId);

  return (
    <div className="stack-lg">
      <div className="panel page-enter">
        <div className="panel-heading split">
          <div><span className="eyebrow">AI Insights</span><h3>Actionable signals from product usage</h3><p>Hardcoded starter insights now, ready to connect to a model-backed insight engine later.</p></div>
          <button className="primary-button" onClick={() => { setRefreshKey((value) => value + 1); pushToast("Insights refreshed"); }}>Refresh</button>
        </div>
      </div>
      <div key={refreshKey} className="stack-lg">
        {cards.map((insight) => <InsightCard key={`${insight.id}-${refreshKey}`} insight={insight} />)}
      </div>
    </div>
  );
}
