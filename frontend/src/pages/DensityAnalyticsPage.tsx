import React, { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const DensityAnalyticsPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [thresholds, setThresholds] = useState({ low_max: 15, moderate_max: 35, high_max: 60 });
  const [savedMsg, setSavedMsg] = useState("");

  const { data: summary } = useQuery({
    queryKey: ["density-summary"],
    queryFn: async () => (await api.get("/traffic/density/summary/")).data,
  });

  const { data: recordsData } = useQuery({
    queryKey: ["density"],
    queryFn: async () => (await api.get("/traffic/density/")).data,
  });

  useEffect(() => {
    if (summary?.thresholds) {
      setThresholds(summary.thresholds);
    }
  }, [summary]);

  const saveThresholds = useMutation({
    mutationFn: () => api.put("/traffic/density/thresholds/", thresholds),
    onSuccess: () => {
      setSavedMsg("Density thresholds updated.");
      queryClient.invalidateQueries({ queryKey: ["density-summary"] });
    },
  });

  const records = recordsData?.results || [];
  const byCamera = summary?.by_camera || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Traffic Density Analytics</h1>
          <p className="tiq-page-subtitle">
            Camera-wise density comparisons, lane distribution, and configurable thresholds.
          </p>
        </div>
      </div>

      <div className="tiq-grid tiq-grid-2" style={{ marginBottom: 20 }}>
        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>
            Camera-Wise Average Density
          </h2>
          <div style={{ height: 240 }}>
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={byCamera}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e0ddd4" />
                <XAxis dataKey="camera__camera_code" />
                <YAxis domain={[0, 100]} />
                <Tooltip />
                <Bar
                  dataKey="avg_density"
                  fill="#c26d10"
                  radius={[4, 4, 0, 0]}
                  name="Avg Density"
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <PermissionGate
          permission="density.configure"
          fallback={
            <div className="tiq-card">
              <h2 className="tiq-card-title" style={{ marginBottom: 10 }}>
                Configured Density Thresholds
              </h2>
              <p style={{ fontSize: "0.86rem", color: "var(--text-secondary)" }}>
                Low ≤ {thresholds.low_max} · Moderate ≤ {thresholds.moderate_max} · High ≤{" "}
                {thresholds.high_max} · Critical &gt; {thresholds.high_max}
              </p>
            </div>
          }
        >
          <div className="tiq-card">
            <h2 className="tiq-card-title" style={{ marginBottom: 12 }}>
              Configure Density Thresholds
            </h2>
            {savedMsg && (
              <div style={{ color: "var(--accent-sage)", fontSize: "0.84rem", marginBottom: 10 }}>
                {savedMsg}
              </div>
            )}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr 1fr",
                gap: 10,
                marginBottom: 14,
              }}
            >
              <div>
                <label className="tiq-label">Low Max</label>
                <input
                  type="number"
                  className="tiq-input"
                  value={thresholds.low_max}
                  onChange={(e) =>
                    setThresholds({ ...thresholds, low_max: Number(e.target.value) })
                  }
                />
              </div>
              <div>
                <label className="tiq-label">Moderate Max</label>
                <input
                  type="number"
                  className="tiq-input"
                  value={thresholds.moderate_max}
                  onChange={(e) =>
                    setThresholds({ ...thresholds, moderate_max: Number(e.target.value) })
                  }
                />
              </div>
              <div>
                <label className="tiq-label">High Max</label>
                <input
                  type="number"
                  className="tiq-input"
                  value={thresholds.high_max}
                  onChange={(e) =>
                    setThresholds({ ...thresholds, high_max: Number(e.target.value) })
                  }
                />
              </div>
            </div>
            <button
              type="button"
              className="tiq-btn tiq-btn-primary"
              onClick={() => saveThresholds.mutate()}
            >
              Save Thresholds
            </button>
          </div>
        </PermissionGate>
      </div>

      <div className="tiq-card">
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>
          Density Observations
        </h2>
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Camera</th>
                <th>Zone</th>
                <th>Vehicles</th>
                <th>Density Score</th>
                <th>Level</th>
                <th>Interval</th>
              </tr>
            </thead>
            <tbody>
              {records.map((r: any) => (
                <tr key={r.id}>
                  <td style={{ fontWeight: 600 }}>{r.camera_code}</td>
                  <td>{r.zone_name}</td>
                  <td>{r.vehicle_count}</td>
                  <td>{r.density_score}</td>
                  <td>
                    <StatusBadge value={r.density_level} />
                  </td>
                  <td>{new Date(r.interval_start).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
