import { AuditEntry, TeamMember, Tenant } from "@/lib/types";

export const tenants: Tenant[] = [
  {
    id: "T001",
    name: "Bank A",
    plan: "Enterprise",
    deployment: "Cloud",
    telemetryEnabled: true,
    apiKey: "fp_live_banka_91a3de7c45"
  },
  {
    id: "T002",
    name: "Bank B",
    plan: "Pro",
    deployment: "Cloud",
    telemetryEnabled: true,
    apiKey: "fp_live_bankb_08c4fd2a91"
  },
  {
    id: "T003",
    name: "Bank C",
    plan: "Enterprise",
    deployment: "On-Prem",
    telemetryEnabled: false,
    apiKey: "fp_live_bankc_77ce1a08df"
  }
];

export const teamMembers: TeamMember[] = [
  { id: "TM1", tenantId: "T001", name: "Nisha Rao", email: "n***@banka.com", role: "Admin" },
  { id: "TM2", tenantId: "T001", name: "Arjun Mehta", email: "a***@banka.com", role: "Analyst" },
  { id: "TM3", tenantId: "T002", name: "Priya Shah", email: "p***@bankb.com", role: "Product" },
  { id: "TM4", tenantId: "T002", name: "Kabir Jain", email: "k***@bankb.com", role: "Security" },
  { id: "TM5", tenantId: "T003", name: "Sana Khan", email: "s***@bankc.com", role: "Admin" },
  { id: "TM6", tenantId: "T003", name: "Rohit Das", email: "r***@bankc.com", role: "Operations" }
];

export const auditEntries: AuditEntry[] = [
  { id: "A1", tenantId: "T001", actor: "n***@banka.com", action: "Changed retention to 90 days", when: "2026-04-04 09:10" },
  { id: "A2", tenantId: "T001", actor: "a***@banka.com", action: "Invited teammate", when: "2026-04-03 17:42" },
  { id: "A3", tenantId: "T002", actor: "p***@bankb.com", action: "Regenerated API key", when: "2026-04-04 08:25" },
  { id: "A4", tenantId: "T002", actor: "k***@bankb.com", action: "Disabled telemetry briefly", when: "2026-04-03 13:18" },
  { id: "A5", tenantId: "T003", actor: "s***@bankc.com", action: "Switched deployment to On-Prem", when: "2026-04-02 15:30" },
  { id: "A6", tenantId: "T003", actor: "r***@bankc.com", action: "Updated team role permissions", when: "2026-04-01 11:02" }
];
