import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/services/api";

export const PermissionsPage: React.FC = () => {
  const [moduleFilter, setModuleFilter] = useState("");
  const { data } = useQuery({
    queryKey: ["permissions", moduleFilter],
    queryFn: async () => {
      const q = moduleFilter ? `?module=${moduleFilter}` : "";
      return (await api.get(`/permissions/${q}`)).data;
    },
  });

  const permissions = data?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Permission Catalog</h1>
          <p className="tiq-page-subtitle">
            Granular backend-enforced permissions across TrafficIQ modules.
          </p>
        </div>
        <input
          className="tiq-input"
          placeholder="Filter by module (e.g. cameras, signals)..."
          value={moduleFilter}
          onChange={(e) => setModuleFilter(e.target.value)}
          style={{ width: 260 }}
        />
      </div>

      <div className="tiq-card">
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Code</th>
                <th>Name</th>
                <th>Module</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {permissions.map((p: any) => (
                <tr key={p.id}>
                  <td style={{ fontFamily: "var(--font-mono)", fontWeight: 600 }}>{p.code}</td>
                  <td>{p.name}</td>
                  <td>{p.module}</td>
                  <td style={{ color: "var(--text-secondary)" }}>{p.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
