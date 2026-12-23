import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";
import type { Camera } from "@/types";

export const MaintenancePage: React.FC = () => {
  const queryClient = useQueryClient();
  const [showModal, setShowModal] = useState(false);
  const [form, setForm] = useState({ camera: "", issue_type: "", priority: "medium", description: "" });

  const { data: reqsData } = useQuery({
    queryKey: ["maintenance"],
    queryFn: async () => (await api.get("/maintenance/")).data,
  });

  const { data: camerasData } = useQuery({
    queryKey: ["cameras-maint"],
    queryFn: async () => (await api.get("/cameras/")).data,
  });

  const createMutation = useMutation({
    mutationFn: () => api.post("/maintenance/", form),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["maintenance"] });
      setShowModal(false);
    },
  });

  const completeMutation = useMutation({
    mutationFn: (id: string) => api.post(`/maintenance/${id}/complete/`, { resolution_notes: "Verified & restored online" }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["maintenance"] }),
  });

  const requests = reqsData?.results || [];
  const cameras: Camera[] = camerasData?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Infrastructure Maintenance</h1>
          <p className="tiq-page-subtitle">Track camera & sensor failures, repair tickets, and hardware restoration.</p>
        </div>
        <PermissionGate permission="maintenance.manage">
          <button type="button" className="tiq-btn tiq-btn-primary" onClick={() => setShowModal(true)}>
            + Log Maintenance Request
          </button>
        </PermissionGate>
      </div>

      <div className="tiq-card">
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Camera</th>
                <th>Issue Type</th>
                <th>Priority</th>
                <th>Status</th>
                <th>Description</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {requests.map((m: any) => (
                <tr key={m.id}>
                  <td style={{ fontWeight: 600 }}>{m.camera_code} — {m.camera_name}</td>
                  <td>{m.issue_type}</td>
                  <td><StatusBadge value={m.priority} /></td>
                  <td><StatusBadge value={m.status} /></td>
                  <td style={{ fontSize: "0.84rem" }}>{m.description}</td>
                  <td>
                    <PermissionGate permission="maintenance.manage">
                      {m.status !== "completed" && (
                        <button type="button" className="tiq-btn tiq-btn-primary tiq-btn-sm" onClick={() => completeMutation.mutate(m.id)}>
                          Complete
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
            <h2 style={{ marginTop: 0 }}>Create Maintenance Request</h2>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                createMutation.mutate();
              }}
              style={{ display: "flex", flexDirection: "column", gap: 12 }}
            >
              <div>
                <label className="tiq-label">Camera</label>
                <select className="tiq-select" value={form.camera} onChange={(e) => setForm({ ...form, camera: e.target.value })} required>
                  <option value="">Select Camera</option>
                  {cameras.map((c) => <option key={c.id} value={c.id}>{c.camera_code} - {c.name}</option>)}
                </select>
              </div>
              <div>
                <label className="tiq-label">Issue Type</label>
                <input className="tiq-input" value={form.issue_type} onChange={(e) => setForm({ ...form, issue_type: e.target.value })} placeholder="Power / Optical / Network" required />
              </div>
              <div>
                <label className="tiq-label">Priority</label>
                <select className="tiq-select" value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value })}>
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="urgent">Urgent</option>
                </select>
              </div>
              <div>
                <label className="tiq-label">Description</label>
                <textarea className="tiq-textarea" rows={3} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} required />
              </div>
              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
                <button type="button" className="tiq-btn tiq-btn-secondary" onClick={() => setShowModal(false)}>Cancel</button>
                <button type="submit" className="tiq-btn tiq-btn-primary">Submit Ticket</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
