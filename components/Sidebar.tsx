"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { navItems } from "@/lib/utils";
import { Icon } from "@/components/Icons";

export function Sidebar({ open, onClose }: { open: boolean; onClose: () => void }) {
  const pathname = usePathname();

  return (
    <>
      <aside className={`sidebar ${open ? "open" : ""}`}>
        <div className="brand-lockup">
          <div className="brand-mark">FP</div>
          <div><h1>FeaturePulse</h1><p>Usage intelligence suite</p></div>
        </div>
        <div className="sidebar-orbit">
          <div className="sidebar-orbit-grid" />
          <div className="sidebar-orbit-copy">
            <span className="eyebrow">Signal Graph</span>
            <strong>Telemetry pulse</strong>
            <p>Multi-tenant behavior intelligence with live product context.</p>
          </div>
        </div>
        <nav className="sidebar-nav">
          {navItems.map((item) => (
            <Link key={item.href} href={item.href} className={`nav-link ${pathname === item.href ? "active" : ""}`} onClick={onClose}>
              <Icon name={item.icon} className="nav-icon" />
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>
        <div className="sidebar-note"><strong>Tenant isolation</strong><span>Data shown is strictly isolated per tenant.</span></div>
      </aside>
      <button className={`sidebar-backdrop ${open ? "show" : ""}`} onClick={onClose} aria-label="Close sidebar" />
    </>
  );
}
