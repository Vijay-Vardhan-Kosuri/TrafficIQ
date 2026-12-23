import React from "react";
import { Link } from "react-router-dom";

export const NotFoundPage: React.FC = () => (
  <div className="tiq-card" style={{ maxWidth: 520, margin: "40px auto", textAlign: "center", padding: 36 }}>
    <h1 style={{ marginTop: 0 }}>404 — Page Not Found</h1>
    <p style={{ color: "var(--text-secondary)" }}>
      The requested TrafficIQ route does not exist.
    </p>
    <Link to="/" className="tiq-btn tiq-btn-primary">Go to Dashboard</Link>
  </div>
);
