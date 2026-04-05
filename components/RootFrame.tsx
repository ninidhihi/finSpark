"use client";

import { ReactNode, useEffect, useState } from "react";
import { usePathname, useRouter } from "next/navigation";
import { Sidebar } from "@/components/Sidebar";
import { Navbar } from "@/components/Navbar";
import { ToastViewport } from "@/components/ToastViewport";
import { useAppContext } from "@/components/AppContext";

export function RootFrame({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { isAuthenticated, telemetry, tenantId } = useAppContext();

  useEffect(() => {
    if (!isAuthenticated && pathname !== "/") router.push("/");
  }, [isAuthenticated, pathname, router]);

  if (pathname === "/") {
    return <>{children}<ToastViewport /></>;
  }

  return (
    <div className="app-shell">
      <div className="app-backdrop">
        <div className="app-glow glow-a" />
        <div className="app-glow glow-b" />
        <div className="app-grid" />
      </div>
      <Sidebar open={sidebarOpen} onClose={() => setSidebarOpen(false)} />
      <div className="shell-content">
        <Navbar onMenuClick={() => setSidebarOpen(true)} />
        <div className="notice-row">
          <div className="tenant-notice">Data shown is strictly isolated per tenant.</div>
          {!telemetry[tenantId] && <div className="tracking-banner">Tracking is disabled for this tenant</div>}
        </div>
        <main className="page-container">{children}</main>
      </div>
      <ToastViewport />
    </div>
  );
}
