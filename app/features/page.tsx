"use client";

import { useState } from "react";
import { FeatureDrawer } from "@/components/FeatureDrawer";
import { FeatureTable } from "@/components/FeatureTable";
import { PageSkeleton } from "@/components/PageSkeleton";
import { usePageReady } from "@/components/usePageReady";
import { useAppContext } from "@/components/AppContext";
import { getFeatureByName, getTenantMetrics } from "@/lib/utils";

export default function FeaturesPage() {
  const { tenantId, pushToast } = useAppContext();
  const ready = usePageReady();
  const [selectedFeatureName, setSelectedFeatureName] = useState<string>();
  if (!ready) return <PageSkeleton />;

  const metrics = getTenantMetrics(tenantId);
  const selectedFeature = selectedFeatureName ? getFeatureByName(tenantId, selectedFeatureName) : undefined;

  return (
    <>
      <div className="stack-lg">
        <FeatureTable
          data={metrics}
          onSelectFeature={setSelectedFeatureName}
          onFlag={(featureName) => pushToast(`Feature flagged: ${featureName}`)}
        />
      </div>
      <FeatureDrawer feature={selectedFeature} onClose={() => setSelectedFeatureName(undefined)} />
    </>
  );
}
