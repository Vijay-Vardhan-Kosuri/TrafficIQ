import React, { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api, extractErrorMessage } from "@/services/api";
import { useAuthStore } from "@/store/authStore";

export const ProfilePage: React.FC = () => {
  const { user, refreshProfile } = useAuthStore();
  const [firstName, setFirstName] = useState(user?.first_name || "");
  const [lastName, setLastName] = useState(user?.last_name || "");
  const [department, setDepartment] = useState(user?.department || "");
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  const { data: historyData } = useQuery({
    queryKey: ["login-history"],
    queryFn: async () => (await api.get("/auth/login-history/")).data,
  });

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await api.patch("/auth/profile/", { first_name: firstName, last_name: lastName, department });
      await refreshProfile();
      setMsg("Profile updated.");
    } catch (error) {
      setErr(extractErrorMessage(error));
    }
  };

  const changePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setMsg("");
    setErr("");
    try {
      await api.post("/auth/change-password/", { current_password: currentPassword, new_password: newPassword });
      setCurrentPassword("");
      setNewPassword("");
      setMsg("Password changed successfully.");
    } catch (error) {
      setErr(extractErrorMessage(error));
    }
  };

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">User Profile & Security</h1>
          <p className="tiq-page-subtitle">Manage your account details, password, and recent login activity.</p>
        </div>
      </div>

      {msg && <div style={{ marginBottom: 14, color: "var(--accent-sage)", fontWeight: 600 }}>{msg}</div>}
      {err && <div style={{ marginBottom: 14, color: "var(--accent-crimson)", fontWeight: 600 }}>{err}</div>}

      <div className="tiq-grid tiq-grid-2" style={{ marginBottom: 20 }}>
        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Profile Details</h2>
          <form onSubmit={saveProfile} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <div>
              <label className="tiq-label">First Name</label>
              <input className="tiq-input" value={firstName} onChange={(e) => setFirstName(e.target.value)} />
            </div>
            <div>
              <label className="tiq-label">Last Name</label>
              <input className="tiq-input" value={lastName} onChange={(e) => setLastName(e.target.value)} />
            </div>
            <div>
              <label className="tiq-label">Department</label>
              <input className="tiq-input" value={department} onChange={(e) => setDepartment(e.target.value)} />
            </div>
            <button type="submit" className="tiq-btn tiq-btn-primary">Update Profile</button>
          </form>
        </div>

        <div className="tiq-card">
          <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Change Password</h2>
          <form onSubmit={changePassword} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <div>
              <label className="tiq-label">Current Password</label>
              <input type="password" className="tiq-input" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} required />
            </div>
            <div>
              <label className="tiq-label">New Password</label>
              <input type="password" className="tiq-input" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} required minLength={8} />
            </div>
            <button type="submit" className="tiq-btn tiq-btn-secondary">Update Password</button>
          </form>
        </div>
      </div>

      <div className="tiq-card">
        <h2 className="tiq-card-title" style={{ marginBottom: 14 }}>Login History</h2>
        <div className="tiq-table-wrap">
          <table className="tiq-table">
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Email</th>
                <th>IP Address</th>
                <th>Outcome</th>
              </tr>
            </thead>
            <tbody>
              {(historyData?.results || []).map((h: any) => (
                <tr key={h.id}>
                  <td>{new Date(h.created_at).toLocaleString()}</td>
                  <td>{h.email_attempted}</td>
                  <td>{h.ip_address || "-"}</td>
                  <td><StatusBadge value={h.success ? "success" : "failed"} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
