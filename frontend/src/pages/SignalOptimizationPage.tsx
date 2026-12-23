import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const SignalOptimizationPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [selectedConfigId, setSelectedConfigId] = useState("");

  const { data: configsData } = useQuery({
    queryKey: ["signal-configs"],
    queryFn: async () => (await api.get("/signals/configurations/")).data,
  });

  const { data: recsData } = useQuery({
    queryKey: ["signal-recommendations"],
    queryFn: async () => (await api.get("/signals/recommendations/")).data,
  });

  const generateMutation = useMutation({
    mutationFn: () =>
      api.post("/signals/recommendations/generate/", {
        signal_config_id: selectedConfigId || configsData?.results?.[0]?.id,
      }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["signal-recommendations"] }),
  });

  const simulateMutation = useMutation({
    mutationFn: (id: string) => api.post(`/signals/recommendations/${id}/simulate/`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["signal-recommendations"] }),
  });

  const approveMutation = useMutation({
    mutationFn: (id: string) => api.post(`/signals/recommendations/${id}/approve/`, { notes: "Approved from console" }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["signal-recommendations"] });
      queryClient.invalidateQueries({ queryKey: ["signal-configs"] });
    },
  });

  const rejectMutation = useMutation({
    mutationFn: (id: string) => api.post(`/signals/recommendations/${id}/reject/`, { notes: "Rejected by admin" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["signal-recommendations"] }),
  });

  const configs = configsData?.results || [];
  const recs = recsData?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Intelligent Signal Optimization</h1>
          <p className="tiq-page-subtitle">
            Human-in-the-loop signal timing recommendations. All controllers run in safe simulation mode until authorized approval.
          </p>
        </div>
      </div>

      <PermissionGate permission="signals.recommend">
        <div className="tiq-card" style={{ marginBottom: 20, display: "flex", gap: 12, alignItems: "flex-end", flexWrap: "wrap" }}>
          <div style={{ minWidth: 240 }}>
            <label className="tiq-label">Intersection Controller</label>
            <select className="tiq-select" value={selectedConfigId || configs[0]?.id || ""} onChange={(e) => setSelectedConfigId(e.target.value)}>
              {configs.map((c: any) => (
                <option key={c.id} value={c.id}>{c.controller_id} — {c.intersection_name}</option>
              ))}
            </select>
          </div>
          <button type="button" className="tiq-btn tiq-btn-primary" disabled={configs.length === 0 || generateMutation.isPending} onClick={() => generateMutation.mutate()}>
            Generate AI Recommendation
          </button>
        </div>
      </PermissionGate>

      <div className="tiq-card" style={{ marginBottom: 20 }}>
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Signal Recommendations Queue</h2>
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Intersection</th>
                <th>Current → Recommended</th>
                <th>Severity</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {recs.map((r: any) => (
                <tr key={r.id}>
                  <td>
                    <Link to={`/signals/${r.id}`} style={{ fontWeight: 600, color: "var(--accent-primary)" }}>
                      {r.intersection_name}
                    </Link>
                    <div style={{ fontSize: "0.78rem", color: "var(--text-secondary)" }}>{r.expected_benefit}</div>
                  </td>
                  <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.8rem" }}>
                    G:{r.current_config?.green_duration_sec}s → G:{r.recommended_config?.green_duration_sec}s
                  </td>
                  <td><StatusBadge value={r.congestion_severity} /></td>
                  <td><StatusBadge value={r.status} /></td>
                  <td style={{ display: "flex", gap: 6, flexWrap: "wrap" }}>
                    <PermissionGate permission="signals.recommend">
                      <button type="button" className="tiq-btn tiq-btn-secondary tiq-btn-sm" onClick={() => simulateMutation.mutate(r.id)}>
                        Simulate
                      </button>
                    </PermissionGate>
                    <PermissionGate permission="signals.approve">
                      {r.status === "pending" && (
                        <>
                          <button type="button" className="tiq-btn tiq-btn-primary tiq-btn-sm" onClick={() => approveMutation.mutate(r.id)}>
                            Approve
                          </button>
                          <button type="button" className="tiq-btn tiq-btn-danger tiq-btn-sm" onClick={() => rejectMutation.mutate(r.id)}>
                            Reject
                          </button>
                        </>
                      )}
                    </PermissionGate>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <div className="tiq-card">
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Active Signal Configurations</h2>
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Controller</th>
                <th>Intersection</th>
                <th>Green / Yellow / Red</th>
                <th>Priority Lane</th>
                <th>Mode</th>
              </tr>
            </thead>
            <tbody>
              {configs.map((c: any) => (
                <tr key={c.id}>
                  <td style={{ fontFamily: "var(--font-mono)", fontWeight: 600 }}>{c.controller_id}</td>
                  <td>{c.intersection_name}</td>
                  <td>{c.green_duration_sec}s / {c.yellow_duration_sec}s / {c.red_duration_sec}s</td>
                  <td>{c.priority_lane}</td>
                  <td><StatusBadge value={c.simulation_mode ? "simulation" : "certified"} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
