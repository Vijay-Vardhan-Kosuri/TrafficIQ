import React from "react";

interface StatCardProps {
  label: string;
  value: string | number;
  sublabel?: string;
  tone?: "default" | "teal" | "amber" | "crimson";
}

export const StatCard: React.FC<StatCardProps> = ({ label, value, sublabel, tone = "default" }) => {
  const borderAccent =
    tone === "teal"
      ? "var(--accent-primary)"
      : tone === "amber"
        ? "var(--accent-amber)"
        : tone === "crimson"
          ? "var(--accent-crimson)"
          : "var(--border-subtle)";

  return (
    <div
      className="tiq-card"
      style={{
        borderTop: `3px solid ${borderAccent}`,
        display: "flex",
        flexDirection: "column",
        gap: 6,
      }}
    >
      <span
        style={{
          fontSize: "0.78rem",
          fontWeight: 600,
          color: "var(--text-secondary)",
          textTransform: "uppercase",
          letterSpacing: "0.03em",
        }}
      >
        {label}
      </span>
      <span
        style={{
          fontSize: "1.65rem",
          fontWeight: 700,
          color: "var(--text-primary)",
          fontFamily: "var(--font-mono)",
        }}
      >
        {value}
      </span>
      {sublabel && (
        <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>{sublabel}</span>
      )}
    </div>
  );
};
