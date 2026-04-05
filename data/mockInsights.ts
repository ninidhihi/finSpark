import { Insight } from "@/lib/types";

export const insights: Insight[] = [
  {
    id: "I1",
    tenantId: "all",
    title: "loan_apply drop-off increased by 62% this week",
    description: "Document Upload to Submit is underperforming across loan_apply journeys. The failure spike is strongest on mobile flows.",
    severity: "critical",
    icon: "warning"
  },
  {
    id: "I2",
    tenantId: "all",
    title: "emi_calculator is predicted to grow 40% next month",
    description: "Usage momentum is rising among Retail and SEO-acquired users, suggesting this feature can anchor more conversion experiments.",
    severity: "info",
    icon: "trend"
  },
  {
    id: "I3",
    tenantId: "all",
    title: "fixed_deposit and investment_portfolio have < 5 uses",
    description: "Both features remain below the healthy usage threshold this month. Consider sunsetting or repositioning them for specific segments.",
    severity: "warning",
    icon: "idea"
  }
];
