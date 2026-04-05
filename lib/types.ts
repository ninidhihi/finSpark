export type Severity = "info" | "warning" | "critical";
export type FeatureStatus = "Active" | "Underused" | "Dead";

export type Tenant = {
  id: string;
  name: string;
  plan: "Free" | "Pro" | "Enterprise";
  deployment: "Cloud" | "On-Prem";
  telemetryEnabled: boolean;
  apiKey: string;
};

export type EventRecord = {
  feature: string;
  userId: string;
  tenantId: string;
  channel: "web" | "mobile" | "api";
  timestamp: string;
};

export type FeatureMetric = {
  name: string;
  tenantId: string;
  totalUses: number;
  uniqueUsers: number;
  avgSessionTime: number;
  lastUsed: string;
  segments: string[];
  trend: number[];
};

export type Insight = {
  id: string;
  tenantId: string | "all";
  title: string;
  description: string;
  severity: Severity;
  icon: "warning" | "trend" | "idea";
};

export type AuditEntry = {
  id: string;
  tenantId: string;
  actor: string;
  action: string;
  when: string;
};

export type TeamMember = {
  id: string;
  tenantId: string;
  name: string;
  email: string;
  role: string;
};
