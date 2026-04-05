"use client";

import { useState } from "react";
import { AuditLog } from "@/components/AuditLog";
import { ConsentToggle } from "@/components/ConsentToggle";
import { PageSkeleton } from "@/components/PageSkeleton";
import { usePageReady } from "@/components/usePageReady";
import { auditEntries, teamMembers } from "@/data/mockTenants";
import { useAppContext } from "@/components/AppContext";
import { getTenantById, maskKey } from "@/lib/utils";

export default function SettingsPage() {
  const { tenantId, telemetry, setTelemetryForTenant, pushToast } = useAppContext();
  const ready = usePageReady();
  const tenant = getTenantById(tenantId);
  const [retention, setRetention] = useState("90 days");
  const [deployment, setDeployment] = useState(tenant.deployment);
  if (!ready) return <PageSkeleton />;

  const tenantTeam = teamMembers.filter((member) => member.tenantId === tenantId);
  const logs = auditEntries.filter((entry) => entry.tenantId === tenantId);

  return (
    <div className="stack-lg">
      <div className="settings-grid">
        <div className="field-card page-enter">
          <div className="panel-heading"><div><h3>Tenant Info</h3><p>Plan, identifiers, and deployment mode.</p></div></div>
          <div className="field-stack">
            <label>Tenant ID<input className="text-input" value={tenant.id} readOnly /></label>
            <label>Tenant Name<input className="text-input" value={tenant.name} readOnly /></label>
            <label>Plan<select className="select-control" value={tenant.plan} disabled>{["Free", "Pro", "Enterprise"].map((plan) => <option key={plan}>{plan}</option>)}</select></label>
            <div className="toggle-row">
              <div><strong>Tracking Toggle</strong><p>Enable or disable telemetry collection for this tenant.</p></div>
              <ConsentToggle enabled={telemetry[tenantId]} onToggle={() => setTelemetryForTenant(tenantId, !telemetry[tenantId])} />
            </div>
          </div>
        </div>

        <div className="field-card page-enter">
          <div className="panel-heading"><div><h3>Security & Sync</h3><p>Manage API credentials, retention, and deployment behavior.</p></div></div>
          <div className="field-stack">
            <div className="toggle-row"><div><strong>API Key</strong><p>{maskKey(tenant.apiKey)}</p></div><button className="ghost-button" onClick={async () => { await navigator.clipboard.writeText(tenant.apiKey); pushToast("API key copied"); }}>Copy</button></div>
            <label>Data Retention<select className="select-control" value={retention} onChange={(event) => setRetention(event.target.value)}><option>30 days</option><option>60 days</option><option>90 days</option></select></label>
            <label>Cloud vs On-Prem<select className="select-control" value={deployment} onChange={(event) => setDeployment(event.target.value as "Cloud" | "On-Prem")}><option>Cloud</option><option>On-Prem</option></select></label>
            {deployment === "On-Prem" && <div className="warning-note">Only aggregated data will sync</div>}
            <button className="primary-button" onClick={() => pushToast("Settings saved")}>Save settings</button>
          </div>
        </div>
      </div>

      <div className="field-card page-enter">
        <div className="panel-heading split">
          <div><h3>Team Members</h3><p>Masked enterprise team directory</p></div>
          <button className="primary-button" onClick={() => pushToast("Invite sent")}>Invite</button>
        </div>
        <div className="table-shell compact">
          <table>
            <thead><tr><th>Name</th><th>Email</th><th>Role</th></tr></thead>
            <tbody>{tenantTeam.map((member) => <tr key={member.id}><td>{member.name}</td><td>{member.email}</td><td>{member.role}</td></tr>)}</tbody>
          </table>
        </div>
      </div>

      <AuditLog data={logs} />
    </div>
  );
}
