import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const CongestionPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [severity, setSeverity] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["congestion", severity],
    queryFn: async () => {
      const q = severity ? `?severity=${severity}` : "";
      return (await api.get(`/traffic/congestion/${q}`)).data;
    },
  });

  const resolveMutation = useMutation({
    mutationFn: (id: string) => api.post(`/traffic/congestion/${id}/resolve/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["congestion"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard-overview"] });
    },
  });

  const events = data?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Congestion Monitoring</h1>
          <p className="tiq-page-subtitle">Automatic congestion detection, severity classification, and duration tracking.</p>
        </div>
        <select className="tiq-select" value={severity} onChange={(e) => setSeverity(e.target.value)} style={{ width: 170 }}>
          <option value="">All Severities</option>
          <option value="normal">Normal</option>
          <option value="slow">Slow</option>
          <option value="heavy">Heavy</option>
          <option value="severe">Severe</option>
        </select>
      </div>

      <div className="tiq-card">
        {isLoading ? (
          <div>Loading congestion events...</div>
        ) : (
          <div className="tiq-table-wrap">
            <table className="tiq-table">
              <thead>
                <tr>
                  <th>Camera</th>
                  <th>Zone</th>
                  <th>Severity</th>
                  <th>Density</th>
                  <th>Speed</th>
                  <th>Status</th>
                  <th>Reason</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {events.map((ev: any) => (
                  <tr key={ev.id}>
                    <td style={{ fontWeight: 600 }}>{ev.camera_code}</td>
                    <td>{ev.zone_name}</td>
                    <td><StatusBadge value={ev.severity} /></td>
                    <td>{ev.density_score}</td>
                    <td>{ev.speed_measurable && ev.avg_speed_kmh != null ? `${ev.avg_speed_kmh} km/h` : "Not measured"}</td>
                    <td><StatusBadge value={ev.is_active ? "active" : "resolved"} /></td>
                    <td style={{ fontSize: "0.8rem", maxWidth: 260 }}>{ev.reason}</td>
                    <td>
                      <PermissionGate permission="incidents.manage">
                        {ev.is_active && (
                          <button type="button" className="tiq-btn tiq-btn-secondary tiq-btn-sm" onClick={() => resolveMutation.mutate(ev.id)}>
                            Resolve
                          </button>
                        )}
                      </PermissionGate>
                    </td>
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
