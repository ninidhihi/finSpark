"use client";

import { EventFeed } from "@/components/EventFeed";
import { FunnelVisualization } from "@/components/FunnelVisualization";
import { HeatmapChart } from "@/components/HeatmapChart";
import { KPICard } from "@/components/KPICard";
import { PageSkeleton } from "@/components/PageSkeleton";
import { TenantComparison } from "@/components/TenantComparison";
import { usePageReady } from "@/components/usePageReady";
import { useAppContext } from "@/components/AppContext";
import { defaultFunnelSteps, getDashboardSummary, getFunnelData, getTenantComparison, getTenantEvents, getTenantMetrics } from "@/lib/utils";

export default function DashboardPage() {
  const { tenantId } = useAppContext();
  const ready = usePageReady();
  if (!ready) return <PageSkeleton />;

  const summary = getDashboardSummary(tenantId);
  const metrics = getTenantMetrics(tenantId);
  const events = getTenantEvents(tenantId);
  const focusFeature = [...metrics].sort((a, b) => b.totalUses - a.totalUses)[0]?.name ?? "loan_apply";
  const comparison = getTenantComparison(focusFeature);
  const funnel = getFunnelData(tenantId, ["Login", "Dashboard", "Apply Feature", "Submit", "Complete"]);

  return (
    <div className="stack-lg">
      <section className="hero-panel page-enter">
        <div className="hero-copy">
          <span className="eyebrow">Overview</span>
          <h3>Product usage command center</h3>
          <p>Live telemetry, journey friction, and adoption health for the active tenant.</p>
        </div>
        <div className="hero-rail">
          <div className="hero-stat">
            <span>Focus feature</span>
            <strong>{focusFeature}</strong>
          </div>
          <div className="hero-stat">
            <span>Health score</span>
            <strong>{Math.max(71, 100 - summary.dropOffRate)}%</strong>
          </div>
          <div className="hero-stat">
            <span>Isolation</span>
            <strong>Strict tenant scope</strong>
          </div>
        </div>
      </section>
      <div className="grid cols-4">
        <KPICard
          label="Total Events Today"
          value={summary.totalEvents}
          accent="var(--primary)"
          eyebrow="Volume"
          detail="Cross-channel traffic is strongest across web and payments flows."
          bars={[28, 40, 52, 66, 84, 73]}
        />
        <KPICard
          label="Active Features"
          value={summary.activeFeatures}
          accent="var(--success)"
          eyebrow="Portfolio"
          detail="Healthy usage concentration across core adoption surfaces."
          bars={[18, 26, 41, 58, 46, 72]}
        />
        <KPICard
          label="Unused Features (< 10 uses)"
          value={summary.unusedFeatures}
          accent="var(--warning)"
          eyebrow="Waste"
          detail="Low-signal modules are visible enough to prioritize cleanup."
          bars={[72, 54, 40, 29, 16, 10]}
        />
        <KPICard
          label="Drop-off Rate"
          value={summary.dropOffRate}
          suffix="%"
          accent="var(--danger)"
          eyebrow="Journey"
          detail="Mid-funnel friction is still the main conversion drag."
          bars={[84, 68, 58, 44, 33, 24]}
        />
      </div>
      <div className="grid cols-2">
        <HeatmapChart data={metrics} />
        <FunnelVisualization data={funnel} title="User Journey Funnel" subtitle={`Flow model based on ${defaultFunnelSteps.join(" -> ")}`} />
      </div>
      <div className="grid cols-2">
        <TenantComparison data={comparison} />
        <EventFeed data={events} />
      </div>
    </div>
  );
}
