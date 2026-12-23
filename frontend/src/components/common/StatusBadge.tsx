import React from "react";

interface StatusBadgeProps {
  value: string;
}

const VARIANT_MAP: Record<string, string> = {
  online: "tiq-badge-success",
  normal: "tiq-badge-success",
  low: "tiq-badge-success",
  completed: "tiq-badge-success",
  approved: "tiq-badge-success",
  resolved: "tiq-badge-success",
  success: "tiq-badge-success",
  active: "tiq-badge-success",

  moderate: "tiq-badge-warning",
  slow: "tiq-badge-warning",
  pending: "tiq-badge-warning",
  processing: "tiq-badge-warning",
  queued: "tiq-badge-warning",
  in_progress: "tiq-badge-warning",
  maintenance: "tiq-badge-warning",
  degraded: "tiq-badge-warning",
  investigating: "tiq-badge-warning",
  warning: "tiq-badge-warning",
  medium: "tiq-badge-warning",

  high: "tiq-badge-danger",
  heavy: "tiq-badge-danger",
  severe: "tiq-badge-danger",
  critical: "tiq-badge-danger",
  offline: "tiq-badge-danger",
  failed: "tiq-badge-danger",
  rejected: "tiq-badge-danger",
  urgent: "tiq-badge-danger",
  open: "tiq-badge-danger",
  denied: "tiq-badge-danger",
};

export const StatusBadge: React.FC<StatusBadgeProps> = ({ value }) => {
  const key = (value || "").toLowerCase();
  const variant = VARIANT_MAP[key] || "tiq-badge-neutral";
  return <span className={`tiq-badge ${variant}`}>{value.replace(/_/g, " ")}</span>;
};
