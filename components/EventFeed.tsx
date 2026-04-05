"use client";

import { useEffect, useState } from "react";
import { EventRecord } from "@/lib/types";
import { getTenantById } from "@/lib/utils";

export function EventFeed({ data }: { data: EventRecord[] }) {
  const [offset, setOffset] = useState(0);
  const visible = data.slice(offset, offset + 7);

  useEffect(() => {
    const interval = window.setInterval(() => {
      setOffset((current) => (current + 1 >= Math.max(data.length - 6, 1) ? 0 : current + 1));
    }, 1800);
    return () => window.clearInterval(interval);
  }, [data.length]);

  return (
    <div className="panel page-enter">
      <div className="panel-heading"><div><h3>Recent Events Feed</h3><p>Live tenant-scoped telemetry stream</p></div></div>
      <div className="table-shell compact">
        <table>
          <thead><tr><th>Timestamp</th><th>Feature</th><th>User ID</th><th>Channel</th><th>Tenant</th></tr></thead>
          <tbody>
            {visible.map((event, index) => (
              <tr key={`${event.timestamp}-${index}`}>
                <td>{new Date(event.timestamp).toLocaleString("en-US", { hour12: false })}</td>
                <td>{event.feature}</td>
                <td>{event.userId}</td>
                <td className="caps">{event.channel}</td>
                <td>{getTenantById(event.tenantId).name}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
