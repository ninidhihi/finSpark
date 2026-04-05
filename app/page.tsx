"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { useAppContext } from "@/components/AppContext";

export default function LandingPage() {
  const router = useRouter();
  const { login, setTenantId } = useAppContext();
  const [tenantValue, setTenantValue] = useState("T001");
  const [email, setEmail] = useState("admin@bank.com");
  const [password, setPassword] = useState("password");

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    login();
    setTenantId(tenantValue);
    window.localStorage.setItem("featurepulse-tenant", tenantValue);
    router.push("/dashboard");
  };

  return (
    <div className="landing-shell">
      <div className="landing-grid">
        <section className="landing-copy page-enter">
          <span className="eyebrow">FeaturePulse</span>
          <h1>Know what your users actually use</h1>
          <p>
            FeaturePulse helps modern software teams track feature adoption, spot drop-offs, find dead product
            surface area, and act on AI-guided insights with enterprise-ready tenant isolation.
          </p>
          <div className="landing-signal">
            <div className="signal-node signal-node-a" />
            <div className="signal-node signal-node-b" />
            <div className="signal-node signal-node-c" />
            <div className="signal-line signal-line-a" />
            <div className="signal-line signal-line-b" />
          </div>
          <div className="metric-strip">
            <div className="mini-stat"><span>Tenants</span><strong>3 live banks</strong></div>
            <div className="mini-stat"><span>Signals</span><strong>Real-time events</strong></div>
            <div className="mini-stat"><span>Security</span><strong>Isolated by tenant</strong></div>
          </div>
        </section>

        <section className="login-card page-enter">
          <div>
            <span className="eyebrow">Login</span>
            <h2>Access your tenant workspace</h2>
            <p>Use tenant ID, work email, and password to open the analytics dashboard.</p>
          </div>
          <form onSubmit={handleSubmit}>
            <label>Tenant ID<input className="text-input" value={tenantValue} onChange={(event) => setTenantValue(event.target.value)} /></label>
            <label>Email<input className="text-input" type="email" value={email} onChange={(event) => setEmail(event.target.value)} /></label>
            <label>Password<input className="text-input" type="password" value={password} onChange={(event) => setPassword(event.target.value)} /></label>
            <button className="primary-button" type="submit">Login to Dashboard</button>
          </form>
        </section>
      </div>
    </div>
  );
}
