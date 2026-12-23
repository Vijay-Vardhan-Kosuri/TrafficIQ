import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PermissionGate } from "@/components/common/PermissionGate";
import { api } from "@/services/api";

export const RolesPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [name, setName] = useState("");
  const [slug, setSlug] = useState("");
  const [description, setDescription] = useState("");

  const { data: rolesData } = useQuery({
    queryKey: ["roles"],
    queryFn: async () => (await api.get("/roles/")).data,
  });

  const createMutation = useMutation({
    mutationFn: () => api.post("/roles/", { name, slug, description }),
    onSuccess: () => {
      setName("");
      setSlug("");
      setDescription("");
      queryClient.invalidateQueries({ queryKey: ["roles"] });
    },
  });

  const roles = rolesData?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Role Management</h1>
          <p className="tiq-page-subtitle">Operational RBAC roles with hierarchical permission inheritance.</p>
        </div>
      </div>

      <PermissionGate permission="roles.manage">
        <div className="tiq-card" style={{ marginBottom: 20, display: "flex", flexWrap: "wrap", gap: 10, alignItems: "flex-end" }}>
          <div style={{ minWidth: 180 }}>
            <label className="tiq-label">Role Name</label>
            <input className="tiq-input" value={name} onChange={(e) => setName(e.target.value)} placeholder="Zone Supervisor" />
          </div>
          <div style={{ minWidth: 150 }}>
            <label className="tiq-label">Slug</label>
            <input className="tiq-input" value={slug} onChange={(e) => setSlug(e.target.value)} placeholder="zone_supervisor" />
          </div>
          <div style={{ flex: 1, minWidth: 200 }}>
            <label className="tiq-label">Description</label>
            <input className="tiq-input" value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Role scope..." />
          </div>
          <button type="button" className="tiq-btn tiq-btn-primary" disabled={!name || !slug} onClick={() => createMutation.mutate()}>
            Create Role
          </button>
        </div>
      </PermissionGate>

      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {roles.map((r: any) => (
          <div key={r.id} className="tiq-card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
              <div>
                <strong style={{ fontSize: "1.02rem" }}>{r.name}</strong>{" "}
                <span style={{ fontFamily: "var(--font-mono)", fontSize: "0.78rem", color: "var(--text-muted)" }}>({r.slug})</span>
              </div>
              {r.parent_role_name && (
                <span className="tiq-badge tiq-badge-neutral">Inherits: {r.parent_role_name}</span>
              )}
            </div>
            <p style={{ margin: "0 0 10px", fontSize: "0.85rem", color: "var(--text-secondary)" }}>{r.description}</p>
            <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
              {(r.effective_permissions || []).map((p: string) => (
                <span key={p} className="tiq-badge tiq-badge-success" style={{ fontFamily: "var(--font-mono)", fontSize: "0.72rem" }}>
                  {p}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
