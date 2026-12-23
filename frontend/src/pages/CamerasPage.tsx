import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api, extractErrorMessage } from "@/services/api";
import type { Camera, TrafficZone } from "@/types";

export const CamerasPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    name: "",
    camera_code: "",
    zone: "",
    location_description: "",
    latitude: "40.7130",
    longitude: "-74.0050",
    stream_type: "rtsp",
    stream_url: "",
    ip_address: "10.24.12.25",
  });

  const { data: camerasData, isLoading } = useQuery({
    queryKey: ["cameras", search],
    queryFn: async () => (await api.get(`/cameras/?search=${encodeURIComponent(search)}`)).data,
  });

  const { data: zonesData } = useQuery({
    queryKey: ["zones"],
    queryFn: async () => (await api.get("/zones/")).data,
  });

  const createMutation = useMutation({
    mutationFn: (payload: any) => api.post("/cameras/", payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cameras"] });
      setShowModal(false);
      setError("");
    },
    onError: (err) => setError(extractErrorMessage(err)),
  });

  const deactivateMutation = useMutation({
    mutationFn: (id: string) => api.post(`/cameras/${id}/deactivate/`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["cameras"] }),
  });

  const cameras: Camera[] = camerasData?.results || [];
  const zones: TrafficZone[] = zonesData?.results || [];

  const handleCreate = (e: React.FormEvent) => {
    e.preventDefault();
    createMutation.mutate({
      ...form,
      latitude: parseFloat(form.latitude),
      longitude: parseFloat(form.longitude),
    });
  };

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">CCTV Camera Management</h1>
          <p className="tiq-page-subtitle">
            Register, monitor, and manage traffic cameras across control zones.
          </p>
        </div>
        <PermissionGate permission="cameras.manage">
          <button
            type="button"
            className="tiq-btn tiq-btn-primary"
            onClick={() => setShowModal(true)}
          >
            + Register Camera
          </button>
        </PermissionGate>
      </div>

      <div className="tiq-card" style={{ marginBottom: 16 }}>
        <input
          className="tiq-input"
          placeholder="Search by camera code, name, or location..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          style={{ maxWidth: 380 }}
        />
      </div>

      <div className="tiq-card">
        {isLoading ? (
          <div>Loading cameras...</div>
        ) : (
          <div className="tiq-table-wrap">
            <table className="tiq-table">
              <thead>
                <tr>
                  <th>Code</th>
                  <th>Name</th>
                  <th>Zone</th>
                  <th>Stream</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {cameras.map((cam) => (
                  <tr key={cam.id}>
                    <td style={{ fontFamily: "var(--font-mono)", fontWeight: 600 }}>
                      {cam.camera_code}
                    </td>
                    <td>{cam.name}</td>
                    <td>{cam.zone_name}</td>
                    <td>{cam.stream_type.toUpperCase()}</td>
                    <td>
                      <StatusBadge value={cam.status} />
                    </td>
                    <td style={{ display: "flex", gap: 8 }}>
                      <Link
                        to={`/cameras/${cam.id}`}
                        className="tiq-btn tiq-btn-secondary tiq-btn-sm"
                      >
                        Details
                      </Link>
                      <PermissionGate permission="cameras.manage">
                        {cam.is_active && (
                          <button
                            type="button"
                            className="tiq-btn tiq-btn-danger tiq-btn-sm"
                            onClick={() => deactivateMutation.mutate(cam.id)}
                          >
                            Deactivate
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

      {showModal && (
        <div className="tiq-modal-backdrop">
          <div className="tiq-modal">
            <h2 style={{ marginTop: 0 }}>Register CCTV Camera</h2>
            {error && (
              <div
                style={{ color: "var(--accent-crimson)", marginBottom: 10, fontSize: "0.85rem" }}
              >
                {error}
              </div>
            )}
            <form
              onSubmit={handleCreate}
              style={{ display: "flex", flexDirection: "column", gap: 12 }}
            >
              <div>
                <label className="tiq-label">Camera Code</label>
                <input
                  className="tiq-input"
                  value={form.camera_code}
                  onChange={(e) => setForm({ ...form, camera_code: e.target.value })}
                  placeholder="CAM-DT-09"
                  required
                />
              </div>
              <div>
                <label className="tiq-label">Camera Name</label>
                <input
                  className="tiq-input"
                  value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })}
                  required
                />
              </div>
              <div>
                <label className="tiq-label">Traffic Zone</label>
                <select
                  className="tiq-select"
                  value={form.zone}
                  onChange={(e) => setForm({ ...form, zone: e.target.value })}
                  required
                >
                  <option value="">Select Zone</option>
                  {zones.map((z) => (
                    <option key={z.id} value={z.id}>
                      {z.code} - {z.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="tiq-label">Location Description</label>
                <input
                  className="tiq-input"
                  value={form.location_description}
                  onChange={(e) => setForm({ ...form, location_description: e.target.value })}
                  required
                />
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                <div>
                  <label className="tiq-label">Latitude</label>
                  <input
                    className="tiq-input"
                    value={form.latitude}
                    onChange={(e) => setForm({ ...form, latitude: e.target.value })}
                    required
                  />
                </div>
                <div>
                  <label className="tiq-label">Longitude</label>
                  <input
                    className="tiq-input"
                    value={form.longitude}
                    onChange={(e) => setForm({ ...form, longitude: e.target.value })}
                    required
                  />
                </div>
              </div>
              <div>
                <label className="tiq-label">Stream Type</label>
                <select
                  className="tiq-select"
                  value={form.stream_type}
                  onChange={(e) => setForm({ ...form, stream_type: e.target.value })}
                >
                  <option value="rtsp">RTSP Stream</option>
                  <option value="upload">Uploaded Video</option>
                  <option value="webcam">Development Webcam</option>
                </select>
              </div>
              <div>
                <label className="tiq-label">Stream URL (stored securely, masked on read)</label>
                <input
                  className="tiq-input"
                  value={form.stream_url}
                  onChange={(e) => setForm({ ...form, stream_url: e.target.value })}
                  placeholder="rtsp://user:pass@10.24.12.25:554/stream"
                />
              </div>
              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10, marginTop: 8 }}>
                <button
                  type="button"
                  className="tiq-btn tiq-btn-secondary"
                  onClick={() => setShowModal(false)}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="tiq-btn tiq-btn-primary"
                  disabled={createMutation.isPending}
                >
                  {createMutation.isPending ? "Saving..." : "Save Camera"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
