import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";
import type { Camera, TrafficZone } from "@/types";

export const IncidentsPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({
    title: "",
    incident_type: "congestion",
    severity: "medium",
    zone: "",
    camera: "",
    description: "",
  });

  const { data: incidentsData } = useQuery({
    queryKey: ["incidents"],
    queryFn: async () => (await api.get("/incidents/")).data,
  });

  const { data: zonesData } = useQuery({
    queryKey: ["zones-inc"],
    queryFn: async () => (await api.get("/zones/")).data,
  });

  const { data: camerasData } = useQuery({
    queryKey: ["cameras-inc"],
    queryFn: async () => (await api.get("/cameras/")).data,
  });

  const createMutation = useMutation({
    mutationFn: (payload: any) => api.post("/incidents/", payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["incidents"] });
      setShowModal(false);
    },
  });

  const resolveMutation = useMutation({
    mutationFn: (id: string) => api.post(`/incidents/${id}/resolve/`, { resolution_notes: "Resolved via operations console" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["incidents"] }),
  });

  const incidents = incidentsData?.results || [];
  const zones: TrafficZone[] = zonesData?.results || [];
  const cameras: Camera[] = camerasData?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Traffic Incident Management</h1>
          <p className="tiq-page-subtitle">Record, track, and resolve operational road incidents.</p>
        </div>
        <PermissionGate permission="incidents.manage">
          <button type="button" className="tiq-btn tiq-btn-primary" onClick={() => setShowModal(true)}>
            + Report Incident
          </button>
        </PermissionGate>
      </div>

      <div className="tiq-card">
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Title</th>
                <th>Zone</th>
                <th>Camera</th>
                <th>Severity</th>
                <th>Status</th>
                <th>Reported By</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {incidents.map((inc: any) => (
                <tr key={inc.id}>
                  <td style={{ fontWeight: 600 }}>{inc.title}</td>
                  <td>{inc.zone_name}</td>
                  <td>{inc.camera_code || "-"}</td>
                  <td><StatusBadge value={inc.severity} /></td>
                  <td><StatusBadge value={inc.status} /></td>
                  <td>{inc.reported_by_email || "-"}</td>
                  <td>
                    <PermissionGate permission="incidents.manage">
                      {inc.status !== "resolved" && (
                        <button type="button" className="tiq-btn tiq-btn-secondary tiq-btn-sm" onClick={() => resolveMutation.mutate(inc.id)}>
                          Resolve
                        </button>
                      )}
                    </PermissionGate>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {showModal && (
        <div className="tiq-modal-backdrop">
          <div className="tiq-modal">
            <h2 style={{ marginTop: 0 }}>Report Traffic Incident</h2>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                createMutation.mutate({ ...form, camera: form.camera || null });
              }}
              style={{ display: "flex", flexDirection: "column", gap: 12 }}
            >
              <div>
                <label className="tiq-label">Incident Title</label>
                <input className="tiq-input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
              </div>
              <div>
                <label className="tiq-label">Zone</label>
                <select className="tiq-select" value={form.zone} onChange={(e) => setForm({ ...form, zone: e.target.value })} required>
                  <option value="">Select Zone</option>
                  {zones.map((z) => <option key={z.id} value={z.id}>{z.name}</option>)}
                </select>
              </div>
              <div>
                <label className="tiq-label">Camera (optional)</label>
                <select className="tiq-select" value={form.camera} onChange={(e) => setForm({ ...form, camera: e.target.value })}>
                  <option value="">None</option>
                  {cameras.map((c) => <option key={c.id} value={c.id}>{c.camera_code} - {c.name}</option>)}
                </select>
              </div>
              <div>
                <label className="tiq-label">Severity</label>
                <select className="tiq-select" value={form.severity} onChange={(e) => setForm({ ...form, severity: e.target.value })}>
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
              </div>
              <div>
                <label className="tiq-label">Description</label>
                <textarea className="tiq-textarea" rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} required />
              </div>
              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
                <button type="button" className="tiq-btn tiq-btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                <button type="submit" className="tiq-btn tiq-btn-primary">Submit Incident</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
