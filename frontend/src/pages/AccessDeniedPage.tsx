import React from "react";
import { Link } from "react-router-dom";

export const AccessDeniedPage: React.FC = () => (
  <div className="tiq-card" style={{ maxWidth: 520, margin: "40px auto", textAlign: "center", padding: 36 }}>
    <h1 style={{ marginTop: 0, color: "var(--accent-crimson)" }}>403 — Access Denied</h1>
    <p style={{ color: "var(--text-secondary)" }}>
      Your current role does not grant permission to access this operational module.
    </p>
    <Link to="/" className="tiq-btn tiq-btn-primary">Return to Dashboard</Link>
  </div>
);
