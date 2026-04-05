import { featureMetrics } from "@/data/mockFeatures";
import { mockEvents } from "@/data/mockEvents";
import { insights } from "@/data/mockInsights";
import { tenants } from "@/data/mockTenants";
import { FeatureMetric, FeatureStatus } from "@/lib/types";

export const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: "dashboard" },
  { href: "/features", label: "Features", icon: "features" },
  { href: "/funnels", label: "Funnels", icon: "funnels" },
  { href: "/insights", label: "Insights", icon: "insights" },
  { href: "/settings", label: "Settings", icon: "settings" }
] as const;

export const defaultFunnelSteps = [
  "Login",
  "Dashboard View",
  "Loan Apply",
  "Document Upload",
  "Submit",
  "Approval"
];

export const getTenantById = (tenantId: string) => tenants.find((tenant) => tenant.id === tenantId) ?? tenants[0];

export const getTenantMetrics = (tenantId: string) => featureMetrics.filter((feature) => feature.tenantId === tenantId);

export const getTenantEvents = (tenantId: string) => mockEvents.filter((event) => event.tenantId === tenantId);

export const getStatus = (uses: number): FeatureStatus => {
  if (uses < 5) return "Dead";
  if (uses < 100) return "Underused";
  return "Active";
};

export const getDashboardSummary = (tenantId: string) => {
  const metrics = getTenantMetrics(tenantId);
  const events = getTenantEvents(tenantId);
  const totalEvents = events.length * 18 + metrics.reduce((sum, item) => sum + Math.round(item.totalUses / 3), 0);
  const activeFeatures = metrics.filter((item) => getStatus(item.totalUses) === "Active").length;
  const unusedFeatures = metrics.filter((item) => item.totalUses < 10).length;
  const loanApply = metrics.find((item) => item.name === "loan_apply");
  const dropOffRate = loanApply ? Math.max(18, 74 - Math.round(loanApply.totalUses / 8)) : 42;

  return {
    totalEvents,
    activeFeatures,
    unusedFeatures,
    dropOffRate
  };
};

export const getFunnelData = (tenantId: string, steps: string[]) => {
  const base = tenantId === "T001" ? 1280 : tenantId === "T002" ? 940 : 710;

  return steps.map((step, index) => {
    const value = Math.max(90, Math.round(base * Math.pow(0.73, index)));
    const next = Math.max(70, Math.round(base * Math.pow(0.73, index + 1)));
    const dropOff = index === steps.length - 1 ? 0 : Math.max(0, Math.round(((value - next) / value) * 100));

    return {
      step,
      value,
      dropOff
    };
  });
};

export const getTenantComparison = (featureName: string) =>
  tenants.map((tenant) => ({
    tenant: tenant.name,
    usage: featureMetrics.find((item) => item.tenantId === tenant.id && item.name === featureName)?.totalUses ?? 0
  }));

export const getInsightSet = (tenantId: string) =>
  insights.filter((insight) => insight.tenantId === "all" || insight.tenantId === tenantId);

export const getFeatureByName = (tenantId: string, featureName: string): FeatureMetric | undefined =>
  featureMetrics.find((item) => item.tenantId === tenantId && item.name === featureName);

export const formatNumber = (value: number) => new Intl.NumberFormat("en-US").format(value);

export const formatSession = (minutes: number) => `${minutes.toFixed(1)} min`;

export const maskKey = (value: string) => `${value.slice(0, 8)}••••••${value.slice(-4)}`;
