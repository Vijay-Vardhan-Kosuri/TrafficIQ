import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { CircleMarker, MapContainer, Popup, TileLayer } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";
import type { Camera, TrafficZone } from "@/types";

export const TrafficMapPage: React.FC = () => {
  const [zoneFilter, setZoneFilter] = useState("");

  const { data: zonesData } = useQuery({
    queryKey: ["map-zones"],
    queryFn: async () => (await api.get("/zones/")).data,
  });

  const { data: camerasData } = useQuery({
    queryKey: ["map-cameras", zoneFilter],
    queryFn: async () => {
      const q = zoneFilter ? `?zone=${zoneFilter}` : "";
      return (await api.get(`/cameras/${q}`)).data;
    },
  });

  const { data: congestionData } = useQuery({
    queryKey: ["map-congestion"],
    queryFn: async () => (await api.get("/traffic/congestion/?is_active=true")).data,
  });

  const zones: TrafficZone[] = zonesData?.results || [];
  const cameras: Camera[] = camerasData?.results || [];
  const activeCongestion = congestionData?.results || [];

  const congestionByCamera = new Map<string, any>();
  activeCongestion.forEach((ev: any) => congestionByCamera.set(ev.camera, ev));

  const center: [number, number] = cameras[0]
    ? [cameras[0].latitude, cameras[0].longitude]
    : [40.7128, -74.006];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Interactive Traffic Map</h1>
          <p className="tiq-page-subtitle">Geospatial camera monitoring, congestion hotspots, and zone filtering.</p>
        </div>
        <select className="tiq-select" value={zoneFilter} onChange={(e) => setZoneFilter(e.target.value)} style={{ width: 220 }}>
          <option value="">All Traffic Zones</option>
          {zones.map((z) => (
            <option key={z.id} value={z.id}>{z.code} — {z.name}</option>
          ))}
        </select>
      </div>

      <div className="tiq-card" style={{ padding: 0, overflow: "hidden", height: 520 }}>
        <MapContainer center={center} zoom={13} style={{ height: "100%", width: "100%" }}>
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          {cameras.map((cam) => {
            const cong = congestionByCamera.get(cam.id);
            const color =
              cong?.severity === "severe" || cong?.severity === "heavy"
                ? "#b83b2b"
                : cong?.severity === "slow"
                  ? "#c26d10"
                  : "#1a6b5c";

            return (
              <CircleMarker
                key={cam.id}
                center={[cam.latitude, cam.longitude]}
                radius={11}
                pathOptions={{ color, fillColor: color, fillOpacity: 0.78 }}
              >
                <Popup>
                  <div style={{ minWidth: 180 }}>
                    <strong>{cam.camera_code} — {cam.name}</strong>
                    <div style={{ fontSize: "0.8rem", margin: "4px 0" }}>{cam.zone_name}</div>
                    <div style={{ marginBottom: 6 }}>
                      <StatusBadge value={cong ? cong.severity : cam.status} />
                    </div>
                    <Link to={`/cameras/${cam.id}`} style={{ color: "#1a6b5c", fontWeight: 600 }}>
                      Open Camera Analytics →
                    </Link>
                  </div>
                </Popup>
              </CircleMarker>
            );
          })}
        </MapContainer>
      </div>
    </div>
  );
};
