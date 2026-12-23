import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";
import type { Camera } from "@/types";

export const LiveMonitoringPage: React.FC = () => {
  const [statusFilter, setStatusFilter] = useState("");
  const { data, isLoading, refetch } = useQuery({
    queryKey: ["live-cameras", statusFilter],
    queryFn: async () => {
      const params = statusFilter ? `?status=${statusFilter}` : "";
      const res = await api.get(`/cameras/${params}`);
      return res.data;
    },
    refetchInterval: 15000,
  });

  const cameras: Camera[] = data?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Live Traffic Monitoring</h1>
          <p className="tiq-page-subtitle">
            Real-time CCTV camera feeds, connection telemetry, and zone status.
          </p>
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <select
            className="tiq-select"
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            style={{ width: 170 }}
          >
            <option value="">All Statuses</option>
            <option value="online">Online</option>
            <option value="offline">Offline</option>
            <option value="maintenance">Maintenance</option>
            <option value="degraded">Degraded</option>
          </select>
          <button type="button" className="tiq-btn tiq-btn-secondary" onClick={() => refetch()}>
            Sync Feeds
          </button>
        </div>
      </div>

      {isLoading ? (
        <div className="tiq-card">Loading live camera feeds...</div>
      ) : (
        <div className="tiq-grid tiq-grid-2">
          {cameras.map((cam) => (
            <div key={cam.id} className="tiq-card">
              <div className="tiq-card-header">
                <div>
                  <div style={{ fontWeight: 700, fontSize: "1rem" }}>
                    {cam.camera_code} — {cam.name}
                  </div>
                  <div style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>
                    {cam.zone_name} · {cam.location_description}
                  </div>
                </div>
                <StatusBadge value={cam.status} />
              </div>

              <div
                style={{
                  backgroundColor: "#232d2b",
                  color: "#d9e1dd",
                  borderRadius: 8,
                  padding: "28px 16px",
                  textAlign: "center",
                  marginBottom: 14,
                  fontFamily: "var(--font-mono)",
                  fontSize: "0.82rem",
                }}
              >
                <div>
                  Stream Type: {cam.stream_type.toUpperCase()} · {cam.resolution} @ {cam.fps} FPS
                </div>
                <div style={{ fontSize: "0.75rem", color: "#9eb0aa", marginTop: 6 }}>
                  {cam.masked_stream_url || "Upload / Local Feed Mode"}
                </div>
              </div>

              <div
                style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}
              >
                <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>
                  Coords: {cam.latitude.toFixed(4)}, {cam.longitude.toFixed(4)}
                </span>
                <div style={{ display: "flex", gap: 8 }}>
                  <Link to={`/cameras/${cam.id}`} className="tiq-btn tiq-btn-primary tiq-btn-sm">
                    Camera Telemetry
                  </Link>
                  <Link to="/videos" className="tiq-btn tiq-btn-secondary tiq-btn-sm">
                    Analyze Footage
                  </Link>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
