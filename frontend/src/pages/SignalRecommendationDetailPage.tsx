import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const SignalRecommendationDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const [notes, setNotes] = useState("");

  const { data: rec, isLoading } = useQuery({
    queryKey: ["signal-rec", id],
    queryFn: async () => (await api.get(`/signals/recommendations/${id}/`)).data,
    enabled: Boolean(id),
  });

  const simulateMutation = useMutation({
    mutationFn: () => api.post(`/signals/recommendations/${id}/simulate/`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["signal-rec", id] }),
  });

  const approveMutation = useMutation({
    mutationFn: () => api.post(`/signals/recommendations/${id}/approve/`, { notes }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["signal-rec", id] }),
  });

  const rejectMutation = useMutation({
    mutationFn: () => api.post(`/signals/recommendations/${id}/reject/`, { notes }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["signal-rec", id] }),
  });

  if (isLoading || !rec) return <div className="tiq-card">Loading signal recommendation...</div>;

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">{rec.intersection_name} ({rec.controller_id})</h1>
          <p className="tiq-page-subtitle">{rec.zone_name} · Recommendation Review & Simulation</p>
        </div>
        <Link to="/signals" className="tiq-btn tiq-btn-secondary">Back to Signals</Link>
      </div>

      <div className="tiq-grid tiq-grid-2" style={{ marginBottom: 20 }}>
        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 12 }}>Timing Comparison</h2>
          <p style={{ fontSize: "0.88rem" }}><strong>Status:</strong> <StatusBadge value={rec.status} /></p>
          <p style={{ fontSize: "0.88rem" }}><strong>Reason:</strong> {rec.reason}</p>
          <p style={{ fontSize: "0.88rem" }}><strong>Expected Benefit:</strong> {rec.expected_benefit}</p>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginTop: 14 }}>
            <div style={{ padding: 12, borderRadius: 8, backgroundColor: "var(--bg-canvas)" }}>
              <div style={{ fontWeight: 700, marginBottom: 6 }}>Current</div>
              <div>Green: {rec.current_config?.green_duration_sec}s</div>
              <div>Red: {rec.current_config?.red_duration_sec}s</div>
              <div>Cycle: {rec.current_config?.cycle_length_sec}s</div>
            </div>
            <div style={{ padding: 12, borderRadius: 8, backgroundColor: "var(--accent-primary-soft)" }}>
              <div style={{ fontWeight: 700, marginBottom: 6 }}>Recommended</div>
              <div>Green: {rec.recommended_config?.green_duration_sec}s</div>
              <div>Red: {rec.recommended_config?.red_duration_sec}s</div>
              <div>Cycle: {rec.recommended_config?.cycle_length_sec}s</div>
            </div>
          </div>
        </div>

        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 12 }}>Simulation & Authorization</h2>
          <PermissionGate permission="signals.recommend">
            <button type="button" className="tiq-btn tiq-btn-secondary" style={{ marginBottom: 14 }} onClick={() => simulateMutation.mutate()}>
              Run Non-Actuating Simulation
            </button>
          </PermissionGate>

          {rec.simulation_result && Object.keys(rec.simulation_result).length > 0 && (
            <div style={{ padding: 12, borderRadius: 8, backgroundColor: "var(--bg-canvas)", marginBottom: 14, fontSize: "0.85rem" }}>
              <div><strong>Baseline Delay:</strong> {rec.simulation_result.baseline_avg_delay_sec}s</div>
              <div><strong>Simulated Delay:</strong> {rec.simulation_result.simulated_avg_delay_sec}s ({rec.simulation_result.delay_change_pct}%)</div>
              <div><strong>Throughput Change:</strong> +{rec.simulation_result.throughput_change_pct}%</div>
              <div><strong>Physical Actuation:</strong> {String(rec.simulation_result.physical_actuation)}</div>
            </div>
          )}

          <PermissionGate permission="signals.approve">
            {rec.status === "pending" && (
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                <textarea className="tiq-textarea" rows={2} placeholder="Review notes..." value={notes} onChange={(e) => setNotes(e.target.value)} />
                <div style={{ display: "flex", gap: 10 }}>
                  <button type="button" className="tiq-btn tiq-btn-primary" onClick={() => approveMutation.mutate()}>
                    Approve Configuration
                  </button>
                  <button type="button" className="tiq-btn tiq-btn-danger" onClick={() => rejectMutation.mutate()}>
                    Reject
                  </button>
                </div>
              </div>
            )}
          </PermissionGate>
        </div>
      </div>
    </div>
  );
};
