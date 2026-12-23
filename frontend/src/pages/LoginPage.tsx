import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { extractErrorMessage } from "@/services/api";
import { useAuthStore } from "@/store/authStore";

const DEMO_ACCOUNTS = [
  { label: "Super Admin", email: "admin@traffic-iq.local" },
  { label: "Traffic Control Admin", email: "zoneadmin@traffic-iq.local" },
  { label: "Traffic Operator", email: "operator@traffic-iq.local" },
  { label: "Traffic Analyst", email: "analyst@traffic-iq.local" },
  { label: "Maintenance Engineer", email: "engineer@traffic-iq.local" },
  { label: "City Auditor (Read-Only)", email: "auditor@traffic-iq.local" },
];

export const LoginPage: React.FC = () => {
  const [email, setEmail] = useState("admin@traffic-iq.local");
  const [password, setPassword] = useState("TrafficIQ@2026!");
  const [error, setError] = useState("");
  const { login, isLoading } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    try {
      await login(email, password);
      navigate("/");
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        backgroundColor: "var(--bg-canvas)",
        padding: 20,
      }}
    >
      <div className="tiq-card" style={{ width: "100%", maxWidth: 440, padding: 32 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 20 }}>
          <div
            style={{
              width: 40,
              height: 40,
              borderRadius: 10,
              backgroundColor: "var(--accent-primary)",
              color: "#faf9f6",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontWeight: 800,
              fontSize: "1.05rem",
            }}
          >
            TQ
          </div>
          <div>
            <h1 style={{ margin: 0, fontSize: "1.35rem", fontWeight: 700 }}>TrafficIQ</h1>
            <p style={{ margin: 0, fontSize: "0.82rem", color: "var(--text-secondary)" }}>
              Intelligent Traffic Management Platform
            </p>
          </div>
        </div>

        {error && (
          <div
            role="alert"
            style={{
              padding: "10px 12px",
              borderRadius: 6,
              backgroundColor: "var(--accent-crimson-soft)",
              color: "var(--accent-crimson)",
              fontSize: "0.84rem",
              marginBottom: 16,
            }}
          >
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} style={{ display: "flex", flexDirection: "column", gap: 14 }}>
          <div>
            <label className="tiq-label" htmlFor="login-email">
              Email Address
            </label>
            <input
              id="login-email"
              type="email"
              className="tiq-input"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>
          <div>
            <label className="tiq-label" htmlFor="login-password">
              Password
            </label>
            <input
              id="login-password"
              type="password"
              className="tiq-input"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            className="tiq-btn tiq-btn-primary"
            disabled={isLoading}
            style={{ marginTop: 4 }}
          >
            {isLoading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <div style={{ marginTop: 18, paddingTop: 16, borderTop: "1px solid var(--border-subtle)" }}>
          <div
            style={{
              fontSize: "0.75rem",
              fontWeight: 600,
              color: "var(--text-secondary)",
              marginBottom: 8,
            }}
          >
            Quick-Fill Demo Role (Local Dev)
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
            {DEMO_ACCOUNTS.map((acc) => (
              <button
                key={acc.email}
                type="button"
                className="tiq-btn tiq-btn-secondary tiq-btn-sm"
                onClick={() => {
                  setEmail(acc.email);
                  setPassword("TrafficIQ@2026!");
                }}
              >
                {acc.label}
              </button>
            ))}
          </div>
        </div>

        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            marginTop: 18,
            fontSize: "0.82rem",
          }}
        >
          <Link to="/forgot-password" style={{ color: "var(--accent-primary)" }}>
            Forgot Password?
          </Link>
          <Link to="/register" style={{ color: "var(--accent-primary)" }}>
            Create Account
          </Link>
        </div>
      </div>
    </div>
  );
};
