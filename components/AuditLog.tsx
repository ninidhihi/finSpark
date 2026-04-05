import { AuditEntry } from "@/lib/types";

export function AuditLog({ data }: { data: AuditEntry[] }) {
  return (
    <div className="panel page-enter">
      <div className="panel-heading"><div><h3>Audit Log</h3><p>Who changed what and when</p></div></div>
      <div className="table-shell compact">
        <table>
          <thead><tr><th>Actor</th><th>Action</th><th>When</th></tr></thead>
          <tbody>{data.map((entry) => <tr key={entry.id}><td>{entry.actor}</td><td>{entry.action}</td><td>{entry.when}</td></tr>)}</tbody>
        </table>
      </div>
    </div>
  );
}
