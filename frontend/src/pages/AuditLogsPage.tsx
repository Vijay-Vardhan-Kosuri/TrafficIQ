import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const AuditLogsPage: React.FC = () => {
  const [search, setSearch] = useState("");
  const { data, isLoading } = useQuery({
    queryKey: ["audit-logs", search],
    queryFn: async () => (await api.get(`/audit-logs/?search=${encodeURIComponent(search)}`)).data,
  });

  const logs = data?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">System Audit Logs</h1>
          <p className="tiq-page-subtitle">Immutable security and operational activity trail.</p>
        </div>
        <input
          className="tiq-input"
          placeholder="Search user, action, or resource..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ width: 280 }}
        />
      </div>

      <div className="tiq-card">
        {isLoading ? (
          <div>Loading audit logs...</div>
        ) : (
          <div className="tiq-table-wrap">
            <table className="tiq-table">
              <thead>
                <tr>
                  <th>Timestamp</th>
                  <th>User</th>
                  <th>Action</th>
                  <th>Resource</th>
                  <th>Status</th>
                  <th>IP</th>
                </tr>
              </thead>
              <tbody>
                {logs.map((l: any) => (
                  <tr key={l.id}>
                    <td style={{ fontSize: "0.8rem" }}>{new Date(l.created_at).toLocaleString()}</td>
                    <td>{l.user_email || "System"}</td>
                    <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.8rem" }}>{l.action}</td>
                    <td>{l.resource_type}</td>
                    <td><StatusBadge value={l.status} /></td>
                    <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.78rem" }}>{l.ip_address || "-"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
