import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { StatCard } from "@/components/common/StatCard";
import { api } from "@/services/api";

export const DetectionsPage: React.FC = () => {
  const [vehicleClass, setVehicleClass] = useState("");

  const { data: stats } = useQuery({
    queryKey: ["detections-stats"],
    queryFn: async () => (await api.get("/detections/statistics/")).data,
  });

  const { data: detectionsData, isLoading } = useQuery({
    queryKey: ["detections", vehicleClass],
    queryFn: async () => {
      const params = vehicleClass ? `?vehicle_class=${vehicleClass}` : "";
      return (await api.get(`/detections/${params}`)).data;
    },
  });

  const detections = detectionsData?.results || [];
  const byClass = stats?.by_class || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Vehicle Detection & Classification</h1>
          <p className="tiq-page-subtitle">
            Bounding box detections, confidence scores, and deduplicated multi-frame tracking.
          </p>
        </div>
        <select
          className="tiq-select"
          value={vehicleClass}
          onChange={(e) => setVehicleClass(e.target.value)}
          style={{ width: 180 }}
        >
          <option value="">All Vehicle Classes</option>
          <option value="car">Car</option>
          <option value="motorcycle">Motorcycle</option>
          <option value="bus">Bus</option>
          <option value="truck">Truck</option>
          <option value="bicycle">Bicycle</option>
        </select>
      </div>

      <div className="tiq-grid tiq-grid-4" style={{ marginBottom: 20 }}>
        <StatCard
          label="Unique Tracked Vehicles"
          value={stats?.unique_tracked_vehicles ?? 0}
          tone="teal"
        />
        <StatCard label="Total Frame Detections" value={stats?.total_frame_detections ?? 0} />
        <StatCard label="Vehicle Categories" value={byClass.length} />
        <StatCard
          label="Top Category"
          value={byClass[0]?.vehicle_class ? byClass[0].vehicle_class.toUpperCase() : "N/A"}
          tone="amber"
        />
      </div>

      <div className="tiq-card" style={{ marginBottom: 20 }}>
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>
          Detections by Vehicle Class
        </h2>
        <div style={{ height: 240 }}>
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byClass}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e0ddd4" />
              <XAxis dataKey="vehicle_class" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#1a6b5c" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="tiq-card">
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>
          Detection Log
        </h2>
        {isLoading ? (
          <div>Loading detections...</div>
        ) : (
          <div className="tiq-table-wrap">
            <table className="tiq-table">
              <thead>
                <tr>
                  <th>Camera</th>
                  <th>Track ID</th>
                  <th>Class</th>
                  <th>Confidence</th>
                  <th>Frame</th>
                  <th>BBox (x, y, w, h)</th>
                </tr>
              </thead>
              <tbody>
                {detections.map((d: any) => (
                  <tr key={d.id}>
                    <td>{d.camera_code || "-"}</td>
                    <td>#{d.tracker_id ?? "-"}</td>
                    <td style={{ textTransform: "capitalize", fontWeight: 600 }}>
                      {d.vehicle_class}
                    </td>
                    <td>{(d.confidence * 100).toFixed(1)}%</td>
                    <td>
                      {d.frame_number} ({d.timestamp_sec}s)
                    </td>
                    <td style={{ fontFamily: "var(--font-mono)", fontSize: "0.78rem" }}>
                      {Math.round(d.bbox_x)}, {Math.round(d.bbox_y)}, {Math.round(d.bbox_w)},{" "}
                      {Math.round(d.bbox_h)}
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
