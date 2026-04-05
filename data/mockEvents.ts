import { EventRecord } from "@/lib/types";

const seed = [
  ["loan_approval", "U***23", "T001", "web", "2026-04-04T10:00:00Z"],
  ["loan_apply", "U***31", "T001", "mobile", "2026-04-04T09:58:00Z"],
  ["upi_payment", "U***84", "T001", "web", "2026-04-04T09:54:00Z"],
  ["account_summary", "U***72", "T001", "api", "2026-04-04T09:51:00Z"],
  ["kyc_verification", "U***18", "T002", "web", "2026-04-04T09:48:00Z"],
  ["fund_transfer", "U***62", "T002", "mobile", "2026-04-04T09:43:00Z"],
  ["statement_download", "U***27", "T002", "web", "2026-04-04T09:38:00Z"],
  ["credit_score_check", "U***41", "T003", "web", "2026-04-04T09:34:00Z"],
  ["emi_calculator", "U***96", "T003", "mobile", "2026-04-04T09:28:00Z"],
  ["customer_support_chat", "U***55", "T003", "web", "2026-04-04T09:23:00Z"],
  ["investment_portfolio", "U***03", "T001", "web", "2026-04-04T09:18:00Z"],
  ["fixed_deposit", "U***09", "T002", "mobile", "2026-04-04T09:12:00Z"]
] as const;

export const mockEvents: EventRecord[] = Array.from({ length: 36 }, (_, index) => {
  const item = seed[index % seed.length];
  return {
    feature: item[0],
    userId: item[1],
    tenantId: item[2],
    channel: item[3] as EventRecord["channel"],
    timestamp: new Date(Date.parse(item[4]) - index * 5 * 60000).toISOString()
  };
});
