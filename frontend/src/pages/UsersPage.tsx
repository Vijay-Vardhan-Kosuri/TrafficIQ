import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PermissionGate } from "@/components/common/PermissionGate";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api, extractErrorMessage } from "@/services/api";
import type { User } from "@/types";

export const UsersPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [showCreate, setShowCreate] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({
    email: "",
    username: "",
    first_name: "",
    last_name: "",
    password: "",
    role_slug: "traffic_operator",
  });

  const { data: usersData } = useQuery({
    queryKey: ["users"],
    queryFn: async () => (await api.get("/users/")).data,
  });

  const { data: rolesData } = useQuery({
    queryKey: ["roles-list"],
    queryFn: async () => (await api.get("/roles/")).data,
  });

  const createMutation = useMutation({
    mutationFn: (payload: any) => api.post("/users/", payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
      setShowCreate(false);
      setError("");
    },
    onError: (err) => setError(extractErrorMessage(err)),
  });

  const statusAction = useMutation({
    mutationFn: ({ id, action }: { id: string; action: "activate" | "deactivate" | "suspend" }) =>
      api.post(`/users/${id}/${action}/`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["users"] }),
  });

  const users: User[] = usersData?.results || [];
  const roles = rolesData?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">User Management</h1>
          <p className="tiq-page-subtitle">
            Manage TrafficIQ operator accounts, activation status, and role assignments.
          </p>
        </div>
        <PermissionGate permission="users.manage">
          <button
            type="button"
            className="tiq-btn tiq-btn-primary"
            onClick={() => setShowCreate(true)}
          >
            + Create User
          </button>
        </PermissionGate>
      </div>

      <div className="tiq-card">
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>User</th>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {users.map((u) => (
                <tr key={u.id}>
                  <td style={{ fontWeight: 600 }}>{u.full_name}</td>
                  <td>{u.email}</td>
                  <td>{u.roles?.[0]?.name || (u.is_superuser ? "Super Admin" : "-")}</td>
                  <td>
                    <StatusBadge
                      value={u.is_suspended ? "rejected" : u.is_active ? "active" : "offline"}
                    />
                  </td>
                  <td style={{ display: "flex", gap: 6 }}>
                    <PermissionGate permission="users.manage">
                      {u.is_active && !u.is_suspended ? (
                        <>
                          <button
                            type="button"
                            className="tiq-btn tiq-btn-secondary tiq-btn-sm"
                            onClick={() => statusAction.mutate({ id: u.id, action: "deactivate" })}
                          >
                            Deactivate
                          </button>
                          <button
                            type="button"
                            className="tiq-btn tiq-btn-danger tiq-btn-sm"
                            onClick={() => statusAction.mutate({ id: u.id, action: "suspend" })}
                          >
                            Suspend
                          </button>
                        </>
                      ) : (
                        <button
                          type="button"
                          className="tiq-btn tiq-btn-primary tiq-btn-sm"
                          onClick={() => statusAction.mutate({ id: u.id, action: "activate" })}
                        >
                          Activate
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

      {showCreate && (
        <div className="tiq-modal-backdrop">
          <div className="tiq-modal">
            <h2 style={{ marginTop: 0 }}>Create User Account</h2>
            {error && (
              <div style={{ color: "var(--accent-crimson)", marginBottom: 10 }}>{error}</div>
            )}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                createMutation.mutate(form);
              }}
              style={{ display: "flex", flexDirection: "column", gap: 12 }}
            >
              <div>
                <label className="tiq-label">Email</label>
                <input
                  type="email"
                  className="tiq-input"
                  value={form.email}
                  onChange={(e) => setForm({ ...form, email: e.target.value })}
                  required
                />
              </div>
              <div>
                <label className="tiq-label">Username</label>
                <input
                  className="tiq-input"
                  value={form.username}
                  onChange={(e) => setForm({ ...form, username: e.target.value })}
                  required
                />
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
                <div>
                  <label className="tiq-label">First Name</label>
                  <input
                    className="tiq-input"
                    value={form.first_name}
                    onChange={(e) => setForm({ ...form, first_name: e.target.value })}
                  />
                </div>
                <div>
                  <label className="tiq-label">Last Name</label>
                  <input
                    className="tiq-input"
                    value={form.last_name}
                    onChange={(e) => setForm({ ...form, last_name: e.target.value })}
                  />
                </div>
              </div>
              <div>
                <label className="tiq-label">Initial Role</label>
                <select
                  className="tiq-select"
                  value={form.role_slug}
                  onChange={(e) => setForm({ ...form, role_slug: e.target.value })}
                >
                  {roles.map((r: any) => (
                    <option key={r.id} value={r.slug}>
                      {r.name}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="tiq-label">Password</label>
                <input
                  type="password"
                  className="tiq-input"
                  value={form.password}
                  onChange={(e) => setForm({ ...form, password: e.target.value })}
                  required
                  minLength={8}
                />
              </div>
              <div style={{ display: "flex", justifyContent: "flex-end", gap: 10 }}>
                <button
                  type="button"
                  className="tiq-btn tiq-btn-secondary"
                  onClick={() => setShowCreate(false)}
                >
                  Cancel
                </button>
                <button type="submit" className="tiq-btn tiq-btn-primary">
                  Create User
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
