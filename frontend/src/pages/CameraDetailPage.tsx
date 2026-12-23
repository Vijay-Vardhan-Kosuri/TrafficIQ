import React from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatCard } from "@/components/common/StatCard";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const CameraDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const queryClient = useQueryClient();

  const { data: camera, isLoading } = useQuery({
    queryKey: ["camera", id],
    queryFn: async () => (await api.get(`/cameras/${id}/`)).data,
    enabled: Boolean(id),
  });

  const { data: stats } = useQuery({
    queryKey: ["camera-stats", id],
    queryFn: async () => (await api.get(`/cameras/${id}/statistics/`)).data,
    enabled: Boolean(id),
  });

  const { data: healthData } = useQuery({
    queryKey: ["camera-health", id],
    queryFn: async () => (await api.get(`/cameras/${id}/health-logs/`)).data,
    enabled: Boolean(id),
  });

  const heartbeatMutation = useMutation({
    mutationFn: () => api.post(`/cameras/${id}/heartbeat/`, { status: "online", latency_ms: 14.2 }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["camera", id] });
      queryClient.invalidateQueries({ queryKey: ["camera-health", id] });
    },
  });

  if (isLoading || !camera) return <div className="tiq-card">Loading camera telemetry...</div>;

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">
            {camera.camera_code} — {camera.name}
          </h1>
          <p className="tiq-page-subtitle">
            {camera.zone_name} · {camera.location_description}
          </p>
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <PermissionGate permission="cameras.manage">
            <button
              type="button"
              className="tiq-btn tiq-btn-primary"
              onClick={() => heartbeatMutation.mutate()}
            >
              Record Health Ping
            </button>
          </PermissionGate>
          <Link to="/cameras" className="tiq-btn tiq-btn-secondary">
            Back to Cameras
          </Link>
        </div>
      </div>

      <div className="tiq-grid tiq-grid-4" style={{ marginBottom: 20 }}>
        <StatCard label="Connection Status" value={camera.status.toUpperCase()} tone="teal" />
        <StatCard label="Total Detections" value={stats?.total_detections ?? 0} />
        <StatCard
          label="Latest Density Score"
          value={stats?.latest_density_score ?? 0}
          tone="amber"
        />
        <StatCard
          label="Density Classification"
          value={(stats?.latest_density_level || "low").toUpperCase()}
        />
      </div>

      <div className="tiq-grid tiq-grid-2">
        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>
            Stream & Hardware Configuration
          </h2>
          <dl
            style={{
              display: "grid",
              gridTemplateColumns: "140px 1fr",
              rowGap: 10,
              fontSize: "0.875rem",
              margin: 0,
            }}
          >
            <dt style={{ color: "var(--text-secondary)" }}>Stream Type</dt>
            <dd style={{ margin: 0 }}>{camera.stream_type.toUpperCase()}</dd>
            <dt style={{ color: "var(--text-secondary)" }}>Masked Stream URL</dt>
            <dd style={{ margin: 0, fontFamily: "var(--font-mono)", fontSize: "0.8rem" }}>
              {camera.masked_stream_url || "N/A"}
            </dd>
            <dt style={{ color: "var(--text-secondary)" }}>Resolution / FPS</dt>
            <dd style={{ margin: 0 }}>
              {camera.resolution} @ {camera.fps} FPS
            </dd>
            <dt style={{ color: "var(--text-secondary)" }}>Coordinates</dt>
            <dd style={{ margin: 0 }}>
              {camera.latitude}, {camera.longitude}
            </dd>
          </dl>
        </div>

        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>
            Recent Camera Health Logs
          </h2>
          <div className="tiq-table-wrap">
            <table className="tiq-table">
              <thead>
                <tr>
                  <th>Status</th>
                  <th>Latency</th>
                  <th>Packet Loss</th>
                  <th>Recorded</th>
                </tr>
              </thead>
              <tbody>
                {(healthData?.results || []).map((log: any) => (
                  <tr key={log.id}>
                    <td>
                      <StatusBadge value={log.status} />
                    </td>
                    <td>{log.latency_ms ?? "-"} ms</td>
                    <td>{log.packet_loss_pct}%</td>
                    <td>{new Date(log.created_at).toLocaleString()}</td>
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
