import { FeatureMetric } from "@/lib/types";

const rows = [
  ["loan_approval", [318, 224, 162], [92, 70, 48], [14.8, 11.4, 9.8], ["Enterprise", "Retail", "Loan Ops"]],
  ["kyc_verification", [282, 199, 145], [130, 99, 70], [10.2, 9.4, 8.5], ["Retail", "Ops", "Compliance"]],
  ["account_summary", [640, 503, 421], [281, 235, 200], [6.4, 5.8, 5.2], ["Retail", "Mobile", "Prime"]],
  ["fund_transfer", [419, 311, 280], [188, 141, 120], [8.3, 7.5, 7.1], ["Retail", "SME", "Digital"]],
  ["statement_download", [154, 108, 83], [60, 44, 30], [5.5, 4.6, 4.1], ["Compliance", "Audit", "Finance"]],
  ["loan_apply", [260, 177, 121], [84, 61, 39], [12.9, 10.8, 8.2], ["Retail", "Acquisition", "Broker"]],
  ["credit_score_check", [192, 129, 76], [75, 49, 26], [7.2, 6.5, 5.3], ["Retail", "Risk", "Cross-sell"]],
  ["emi_calculator", [119, 94, 70], [57, 41, 28], [9.1, 7.8, 6.4], ["Loan Ops", "Retail", "SEO"]],
  ["customer_support_chat", [87, 74, 63], [42, 31, 26], [11.4, 10.3, 9.1], ["Support", "Digital", "Retention"]],
  ["investment_portfolio", [8, 6, 3], [4, 3, 2], [2.1, 1.8, 1.2], ["Wealth", "Affluent", "Advisory"]],
  ["fixed_deposit", [4, 7, 2], [2, 4, 1], [1.8, 2.2, 0.9], ["Retail", "Branch", "Savings"]],
  ["upi_payment", [564, 428, 389], [240, 188, 170], [4.3, 3.9, 3.7], ["Retail", "Mobile", "Payments"]]
] as const;

const tenants = ["T001", "T002", "T003"] as const;

const buildTrend = (base: number) =>
  Array.from({ length: 30 }, (_, index) => Math.max(0, Math.round(base * (0.68 + (index / 45)) + ((index % 5) - 2) * 3)));

export const featureMetrics: FeatureMetric[] = rows.flatMap(([name, totals, users, sessions, segments]) =>
  tenants.map((tenantId, index) => ({
    name,
    tenantId,
    totalUses: totals[index],
    uniqueUsers: users[index],
    avgSessionTime: sessions[index],
    lastUsed: `2026-04-0${Math.min(index + 2, 4)} ${10 + index}:1${index}`,
    segments: Array.from(segments),
    trend: buildTrend(totals[index])
  }))
);
