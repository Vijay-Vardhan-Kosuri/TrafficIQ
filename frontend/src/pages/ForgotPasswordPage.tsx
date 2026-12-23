import React, { useState } from "react";
import { Link } from "react-router-dom";
import { api, extractErrorMessage } from "@/services/api";

export const ForgotPasswordPage: React.FC = () => {
  const [email, setEmail] = useState("");
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [step, setStep] = useState<"request" | "confirm">("request");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      const res = await api.post("/auth/password-reset/", { email });
      setMessage(res.data.message);
      if (res.data.reset_token) {
        setToken(res.data.reset_token);
      }
      setStep("confirm");
    } catch (err) {
      setError(extractErrorMessage(err));
    }
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setMessage("");
    try {
      const res = await api.post("/auth/password-reset/confirm/", {
        token,
        new_password: newPassword,
      });
      setMessage(res.data.message);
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
        <h1 style={{ margin: "0 0 8px", fontSize: "1.3rem" }}>Reset Password</h1>
        <p style={{ margin: "0 0 18px", fontSize: "0.84rem", color: "var(--text-secondary)" }}>
          {step === "request"
            ? "Enter your account email to request a reset token."
            : "Enter your reset token and new password."}
        </p>

        {error && (
          <div
            style={{
              padding: 10,
              borderRadius: 6,
              backgroundColor: "var(--accent-crimson-soft)",
              color: "var(--accent-crimson)",
              fontSize: "0.84rem",
              marginBottom: 14,
            }}
          >
            {error}
          </div>
        )}
        {message && (
          <div
            style={{
              padding: 10,
              borderRadius: 6,
              backgroundColor: "var(--accent-sage-soft)",
              color: "var(--accent-sage)",
              fontSize: "0.84rem",
              marginBottom: 14,
            }}
          >
            {message}
          </div>
        )}

        {step === "request" ? (
          <form
            onSubmit={requestReset}
            style={{ display: "flex", flexDirection: "column", gap: 12 }}
          >
            <div>
              <label className="tiq-label">Email Address</label>
              <input
                type="email"
                className="tiq-input"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="tiq-btn tiq-btn-primary">
              Send Reset Token
            </button>
          </form>
        ) : (
          <form
            onSubmit={confirmReset}
            style={{ display: "flex", flexDirection: "column", gap: 12 }}
          >
            <div>
              <label className="tiq-label">Reset Token</label>
              <input
                className="tiq-input"
                value={token}
                onChange={(e) => setToken(e.target.value)}
                required
              />
            </div>
            <div>
              <label className="tiq-label">New Password</label>
              <input
                type="password"
                className="tiq-input"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
                minLength={8}
              />
            </div>
            <button type="submit" className="tiq-btn tiq-btn-primary">
              Update Password
            </button>
          </form>
        )}

        <div style={{ marginTop: 16, fontSize: "0.84rem" }}>
          <Link to="/login" style={{ color: "var(--accent-primary)" }}>
            Back to Sign In
          </Link>
        </div>
      </div>
    </div>
  );
};
