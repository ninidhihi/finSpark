"use client";

import { useRouter } from "next/navigation";
import { tenants } from "@/data/mockTenants";
import { useAppContext } from "@/components/AppContext";
import { getTenantById } from "@/lib/utils";
import { Icon } from "@/components/Icons";

export function Navbar({ onMenuClick }: { onMenuClick: () => void }) {
  const router = useRouter();
  const { tenantId, setTenantId, theme, toggleTheme, logout } = useAppContext();
  const tenant = getTenantById(tenantId);

  return (
    <header className="topbar">
      <div className="topbar-left">
        <button className="icon-button mobile-only" onClick={onMenuClick} aria-label="Open navigation"><Icon name="menu" className="small-icon" /></button>
        <div><span className="eyebrow">Active Workspace</span><h2>{tenant.name}</h2></div>
        <div className="context-chip">
          <span className="context-dot" />
          Live telemetry
        </div>
      </div>
      <div className="topbar-actions">
        <select className="tenant-select" value={tenantId} onChange={(event) => setTenantId(event.target.value)}>
          {tenants.map((item) => <option key={item.id} value={item.id}>{item.name} ({item.id})</option>)}
        </select>
        <button className="icon-button" onClick={toggleTheme} aria-label="Toggle dark mode"><Icon name={theme === "light" ? "moon" : "sun"} className="small-icon" /></button>
        <div className="avatar-pill"><span>AM</span></div>
        <button className="ghost-button" onClick={() => { logout(); router.push("/"); }}>
          <Icon name="logout" className="small-icon" />
          Logout
        </button>
      </div>
    </header>
  );
}
