import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, extractErrorMessage } from "@/services/api";

export const RegisterPage: React.FC = () => {
  const [form, setForm] = useState({
    email: "",
    username: "",
    first_name: "",
    last_name: "",
    department: "Traffic Operations",
    password: "",
    confirm_password: "",
  });
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    setSubmitting(true);
    try {
      const res = await api.post("/auth/register/", form);
      setSuccess(res.data.message || "Registration successful.");
      setTimeout(() => navigate("/login"), 1200);
    } catch (err) {
      setError(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div style={{ minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", backgroundColor: "var(--bg-canvas)", padding: 20 }}>
      <div className="tiq-card" style={{ width: "100%", maxWidth: 480, padding: 32 }}>
        <h1 style={{ margin: "0 0 6px", fontSize: "1.35rem" }}>Create TrafficIQ Account</h1>
        <p style={{ margin: "0 0 20px", fontSize: "0.84rem", color: "var(--text-secondary)" }}>
          New registrations start with City Authority / Read-Only Auditor access until elevated by an administrator.
        </p>

        {error && (
          <div style={{ padding: 10, borderRadius: 6, backgroundColor: "var(--accent-crimson-soft)", color: "var(--accent-crimson)", fontSize: "0.84rem", marginBottom: 14 }}>
            {error}
          </div>
        )}
        {success && (
          <div style={{ padding: 10, borderRadius: 6, backgroundColor: "var(--accent-sage-soft)", color: "var(--accent-sage)", fontSize: "0.84rem", marginBottom: 14 }}>
            {success}
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div className="tiq-grid tiq-grid-2" style={{ gridTemplateColumns: "1fr 1fr", gap: 10 }}>
            <div>
              <label className="tiq-label">First Name</label>
              <input className="tiq-input" value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} required />
            </div>
            <div>
              <label className="tiq-label">Last Name</label>
              <input className="tiq-input" value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} required />
            </div>
          </div>
          <div>
            <label className="tiq-label">Username</label>
            <input className="tiq-input" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} required />
          </div>
          <div>
            <label className="tiq-label">Email Address</label>
            <input type="email" className="tiq-input" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
          </div>
          <div>
            <label className="tiq-label">Department</label>
            <input className="tiq-input" value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} />
          </div>
          <div>
            <label className="tiq-label">Password (min 8 characters)</label>
            <input type="password" className="tiq-input" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required minLength={8} />
          </div>
          <div>
            <label className="tiq-label">Confirm Password</label>
            <input type="password" className="tiq-input" value={form.confirm_password} onChange={(e) => setForm({ ...form, confirm_password: e.target.value })} required minLength={8} />
          </div>
          <button type="submit" className="tiq-btn tiq-btn-primary" disabled={submitting}>
            {submitting ? "Registering..." : "Register Account"}
          </button>
        </form>

        <div style={{ marginTop: 16, fontSize: "0.84rem" }}>
          Already have an account?{" "}
          <Link to="/login" style={{ color: "var(--accent-primary)" }}>
            Sign In
          </Link>
        </div>
      </div>
    </div>
  );
};
