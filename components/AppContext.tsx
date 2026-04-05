"use client";

import { createContext, ReactNode, useContext, useEffect, useMemo, useState } from "react";
import { tenants } from "@/data/mockTenants";

type Toast = {
  id: number;
  message: string;
};

type AppContextValue = {
  tenantId: string;
  setTenantId: (tenantId: string) => void;
  theme: "light" | "dark";
  toggleTheme: () => void;
  telemetry: Record<string, boolean>;
  setTelemetryForTenant: (tenantId: string, enabled: boolean) => void;
  isAuthenticated: boolean;
  login: () => void;
  logout: () => void;
  toasts: Toast[];
  pushToast: (message: string) => void;
};

const AppContext = createContext<AppContextValue | null>(null);

const STORAGE_KEYS = {
  tenant: "featurepulse-tenant",
  theme: "featurepulse-theme",
  telemetry: "featurepulse-telemetry",
  auth: "featurepulse-auth"
} as const;

export function AppProvider({ children }: { children: ReactNode }) {
  const [tenantId, setTenantIdState] = useState("T001");
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [telemetry, setTelemetry] = useState<Record<string, boolean>>(
    Object.fromEntries(tenants.map((tenant) => [tenant.id, tenant.telemetryEnabled]))
  );
  const [toasts, setToasts] = useState<Toast[]>([]);

  useEffect(() => {
    const savedTenant = window.localStorage.getItem(STORAGE_KEYS.tenant);
    const savedTheme = window.localStorage.getItem(STORAGE_KEYS.theme) as "light" | "dark" | null;
    const savedTelemetry = window.localStorage.getItem(STORAGE_KEYS.telemetry);
    const savedAuth = window.localStorage.getItem(STORAGE_KEYS.auth);

    if (savedTenant) setTenantIdState(savedTenant);
    if (savedTheme) setTheme(savedTheme);
    if (savedTelemetry) setTelemetry(JSON.parse(savedTelemetry));
    if (savedAuth === "true") setIsAuthenticated(true);
  }, []);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    window.localStorage.setItem(STORAGE_KEYS.theme, theme);
  }, [theme]);

  const setTenantId = (nextTenantId: string) => {
    setTenantIdState(nextTenantId);
    window.localStorage.setItem(STORAGE_KEYS.tenant, nextTenantId);
  };

  const setTelemetryForTenant = (nextTenantId: string, enabled: boolean) => {
    setTelemetry((current) => {
      const next = { ...current, [nextTenantId]: enabled };
      window.localStorage.setItem(STORAGE_KEYS.telemetry, JSON.stringify(next));
      return next;
    });
  };

  const login = () => {
    setIsAuthenticated(true);
    window.localStorage.setItem(STORAGE_KEYS.auth, "true");
  };

  const logout = () => {
    setIsAuthenticated(false);
    window.localStorage.setItem(STORAGE_KEYS.auth, "false");
  };

  const toggleTheme = () => setTheme((current) => (current === "light" ? "dark" : "light"));

  const pushToast = (message: string) => {
    const id = Date.now();
    setToasts((current) => [...current, { id, message }]);
    window.setTimeout(() => {
      setToasts((current) => current.filter((toast) => toast.id !== id));
    }, 2600);
  };

  const value = useMemo(
    () => ({
      tenantId,
      setTenantId,
      theme,
      toggleTheme,
      telemetry,
      setTelemetryForTenant,
      isAuthenticated,
      login,
      logout,
      toasts,
      pushToast
    }),
    [tenantId, theme, telemetry, isAuthenticated, toasts]
  );

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useAppContext() {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error("useAppContext must be used within AppProvider");
  }
  return context;
}
