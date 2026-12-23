import React from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { StatCard } from "@/components/common/StatCard";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const DashboardPage: React.FC = () => {
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["dashboard-overview"],
    queryFn: async () => {
      const res = await api.get("/dashboard/overview/");
      return res.data;
    },
    refetchInterval: 20000,
  });

  if (isLoading) {
    return <div className="tiq-card">Loading TrafficIQ operations overview...</div>;
  }

  const kpis = data?.kpis || {};
  const chartData = (data?.recent_density || []).map((item: any) => ({
    camera: item.camera__camera_code,
    density: item.density_score,
    vehicles: item.vehicle_count,
  }));

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Traffic Operations Dashboard</h1>
          <p className="tiq-page-subtitle">
            Real-time corridor telemetry, AI vehicle analytics, congestion alerts, and signal
            optimization queue.
          </p>
        </div>
        <button type="button" className="tiq-btn tiq-btn-secondary" onClick={() => refetch()}>
          Refresh Metrics
        </button>
      </div>

      <div className="tiq-grid tiq-grid-4" style={{ marginBottom: 20 }}>
        <StatCard
          label="Monitored Cameras"
          value={kpis.total_cameras ?? 0}
          sublabel={`${kpis.active_cameras ?? 0} Online · ${kpis.inactive_cameras ?? 0} Inactive`}
          tone="teal"
        />
        <StatCard
          label="Detected Vehicles"
          value={kpis.total_detected_vehicles ?? 0}
          sublabel={`Avg Density: ${kpis.current_avg_density ?? 0} / 100`}
          tone="default"
        />
        <StatCard
          label="Congested Roads"
          value={kpis.congested_roads ?? 0}
          sublabel={`${kpis.normal_roads ?? 0} Normal Flow · ${kpis.open_incidents ?? 0} Open Incidents`}
          tone="crimson"
        />
        <StatCard
          label="Pending Signal Reviews"
          value={kpis.pending_signal_recommendations ?? 0}
          sublabel={
            kpis.average_vehicle_speed_kmh != null
              ? `Measured Speed: ${kpis.average_vehicle_speed_kmh} km/h`
              : "Speed: Uncalibrated (Density Mode)"
          }
          tone="amber"
        />
      </div>

      <div className="tiq-grid tiq-grid-2" style={{ marginBottom: 20 }}>
        <div className="tiq-card">
          <div className="tiq-card-header">
            <h2 className="tiq-card-title">Recent Camera Density Scores</h2>
            <Link to="/density" style={{ fontSize: "0.82rem", color: "var(--accent-primary)" }}>
              Full Analytics →
            </Link>
          </div>
          <div style={{ height: 260 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e0ddd4" />
                <XAxis dataKey="camera" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="density" fill="#1a6b5c" radius={[4, 4, 0, 0]} name="Density Score" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="tiq-card">
          <div className="tiq-card-header">
            <h2 className="tiq-card-title">Critical Congestion Locations</h2>
            <Link to="/congestion" style={{ fontSize: "0.82rem", color: "var(--accent-primary)" }}>
              Monitor All →
            </Link>
          </div>
          {(data?.critical_locations || []).length === 0 ? (
            <p style={{ color: "var(--text-secondary)", fontSize: "0.88rem" }}>
              No critical or heavy congestion hotspots active.
            </p>
          ) : (
            <div className="tiq-table-wrap">
              <table className="tiq-table">
                <thead>
                  <tr>
                    <th>Camera</th>
                    <th>Location</th>
                    <th>Density</th>
                    <th>Severity</th>
                  </tr>
                </thead>
                <tbody>
                  {data.critical_locations.map((loc: any) => (
                    <tr key={loc.camera__id}>
                      <td>
                        <Link
                          to={`/cameras/${loc.camera__id}`}
                          style={{ color: "var(--accent-primary)", fontWeight: 600 }}
                        >
                          {loc.camera__camera_code}
                        </Link>
                      </td>
                      <td>{loc.camera__name}</td>
                      <td>{loc.density_score}</td>
                      <td>
                        <StatusBadge value={loc.severity} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      <div className="tiq-grid tiq-grid-2">
        <div className="tiq-card">
          <div className="tiq-card-header">
            <h2 className="tiq-card-title">Pending Signal Optimization Recommendations</h2>
            <Link to="/signals" style={{ fontSize: "0.82rem", color: "var(--accent-primary)" }}>
              Review Queue →
            </Link>
          </div>
          {(data?.pending_recommendations || []).length === 0 ? (
            <p style={{ color: "var(--text-secondary)", fontSize: "0.88rem" }}>
              No pending signal recommendations.
            </p>
          ) : (
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              {data.pending_recommendations.map((rec: any) => (
                <div
                  key={rec.id}
                  style={{
                    padding: 12,
                    borderRadius: 8,
                    border: "1px solid var(--border-subtle)",
                    backgroundColor: "var(--bg-canvas)",
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    gap: 10,
                  }}
                >
                  <div>
                    <div style={{ fontWeight: 600, fontSize: "0.9rem" }}>
                      {rec.signal_config__intersection_name}
                    </div>
                    <div style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
                      {rec.expected_benefit}
                    </div>
                  </div>
                  <Link to={`/signals/${rec.id}`} className="tiq-btn tiq-btn-primary tiq-btn-sm">
                    Inspect
                  </Link>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="tiq-card">
          <div className="tiq-card-header">
            <h2 className="tiq-card-title">Recent Operational Activity</h2>
            <Link
              to="/admin/audit-logs"
              style={{ fontSize: "0.82rem", color: "var(--accent-primary)" }}
            >
              Audit Trail →
            </Link>
          </div>
          <div className="tiq-table-wrap">
            <table className="tiq-table">
              <thead>
                <tr>
                  <th>Action</th>
                  <th>Actor</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {(data?.recent_activity || []).map((act: any) => (
                  <tr key={act.id}>
                    <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.8rem" }}>
                      {act.action}
                    </td>
                    <td>{act.user_email || "System"}</td>
                    <td>
                      <StatusBadge value={act.status} />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};
