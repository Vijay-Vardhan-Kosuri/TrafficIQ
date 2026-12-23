import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatCard } from "@/components/common/StatCard";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";
import type { Camera } from "@/types";

export const PredictionPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [cameraId, setCameraId] = useState("");
  const [horizon, setHorizon] = useState(30);

  const { data: camerasData } = useQuery({
    queryKey: ["cameras-pred"],
    queryFn: async () => (await api.get("/cameras/")).data,
  });

  const { data: predsData } = useQuery({
    queryKey: ["predictions"],
    queryFn: async () => (await api.get("/traffic/predictions/")).data,
  });

  const { data: evalData } = useQuery({
    queryKey: ["predictions-eval"],
    queryFn: async () => (await api.get("/traffic/predictions/evaluate/")).data,
  });

  const generateMutation = useMutation({
    mutationFn: () =>
      api.post("/traffic/predictions/generate/", {
        camera_id: cameraId || camerasData?.results?.[0]?.id,
        horizon_minutes: horizon,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["predictions"] });
      queryClient.invalidateQueries({ queryKey: ["predictions-eval"] });
    },
  });

  const cameras: Camera[] = camerasData?.results || [];
  const predictions = predsData?.results || [];
  const metrics = evalData?.validation_metrics || {};

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">ML Traffic Condition Prediction</h1>
          <p className="tiq-page-subtitle">Short-term Random Forest forecasts with uncertainty intervals and model evaluation metrics.</p>
        </div>
      </div>

      <div className="tiq-grid tiq-grid-4" style={{ marginBottom: 20 }}>
        <StatCard label="Validation MAE" value={metrics.mae ?? "-"} sublabel="Mean Absolute Error" tone="teal" />
        <StatCard label="Validation RMSE" value={metrics.rmse ?? "-"} sublabel="Root Mean Squared Error" />
        <StatCard label="R² Score" value={metrics.r2 ?? "-"} sublabel={`${metrics.test_sample_count ?? 0} held-out samples`} tone="amber" />
        <StatCard label="Stored Forecasts" value={predictions.length} />
      </div>

      <PermissionGate permission="predictions.run">
        <div className="tiq-card" style={{ marginBottom: 20, display: "flex", flexWrap: "wrap", gap: 12, alignItems: "flex-end" }}>
          <div style={{ minWidth: 220 }}>
            <label className="tiq-label">Camera</label>
            <select className="tiq-select" value={cameraId || cameras[0]?.id || ""} onChange={(e) => setCameraId(e.target.value)}>
              {cameras.map((c) => (
                <option key={c.id} value={c.id}>{c.camera_code} - {c.name}</option>
              ))}
            </select>
          </div>
          <div style={{ minWidth: 160 }}>
            <label className="tiq-label">Forecast Horizon</label>
            <select className="tiq-select" value={horizon} onChange={(e) => setHorizon(Number(e.target.value))}>
              <option value={15}>15 Minutes</option>
              <option value={30}>30 Minutes</option>
              <option value={60}>60 Minutes</option>
            </select>
          </div>
          <button
            type="button"
            className="tiq-btn tiq-btn-primary"
            disabled={generateMutation.isPending || cameras.length === 0}
            onClick={() => generateMutation.mutate()}
          >
            {generateMutation.isPending ? "Generating..." : "Generate Forecast"}
          </button>
        </div>
      </PermissionGate>

      <div className="tiq-card" style={{ marginBottom: 20 }}>
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Predicted Density & Confidence Bounds</h2>
        <div style={{ height: 240 }}>
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={predictions.slice(0, 12).reverse()}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e0ddd4" />
              <XAxis dataKey="camera_code" />
              <YAxis domain={[0, 100]} />
              <Tooltip />
              <Area type="monotone" dataKey="confidence_upper" stroke="#c26d10" fill="#f9edd8" name="Upper 90%" />
              <Area type="monotone" dataKey="predicted_density" stroke="#1a6b5c" fill="#e1efe9" name="Predicted Density" />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="tiq-card">
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Prediction History</h2>
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Camera</th>
                <th>Horizon</th>
                <th>Predicted Density</th>
                <th>90% Interval</th>
                <th>Congestion Prob</th>
                <th>Condition</th>
              </tr>
            </thead>
            <tbody>
              {predictions.map((p: any) => (
                <tr key={p.id}>
                  <td style={{ fontWeight: 600 }}>{p.camera_code}</td>
                  <td>{p.horizon_minutes} min</td>
                  <td>{p.predicted_density}</td>
                  <td>{p.confidence_lower} – {p.confidence_upper}</td>
                  <td>{(p.congestion_probability * 100).toFixed(1)}%</td>
                  <td><StatusBadge value={p.expected_condition} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
