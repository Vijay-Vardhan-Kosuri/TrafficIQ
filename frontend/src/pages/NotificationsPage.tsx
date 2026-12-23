import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { StatusBadge } from "@/components/common/StatusBadge";
import { api } from "@/services/api";

export const NotificationsPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [unreadOnly, setUnreadOnly] = useState(false);

  const { data } = useQuery({
    queryKey: ["notifications", unreadOnly],
    queryFn: async () => {
      const q = unreadOnly ? "?is_read=false" : "";
      return (await api.get(`/notifications/${q}`)).data;
    },
  });

  const markReadMutation = useMutation({
    mutationFn: (id: string) => api.post(`/notifications/${id}/mark-read/`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      queryClient.invalidateQueries({ queryKey: ["notifications-unread-count"] });
    },
  });

  const markAllMutation = useMutation({
    mutationFn: () => api.post("/notifications/mark-all-read/"),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      queryClient.invalidateQueries({ queryKey: ["notifications-unread-count"] });
    },
  });

  const items = data?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">Operational Notifications</h1>
          <p className="tiq-page-subtitle">Role- and zone-scoped alerts for congestion, camera health, and signal approvals.</p>
        </div>
        <div style={{ display: "flex", gap: 10 }}>
          <button type="button" className="tiq-btn tiq-btn-secondary" onClick={() => setUnreadOnly(!unreadOnly)}>
            {unreadOnly ? "Show All" : "Unread Only"}
          </button>
          <button type="button" className="tiq-btn tiq-btn-primary" onClick={() => markAllMutation.mutate()}>
            Mark All Read
          </button>
        </div>
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
        {items.length === 0 ? (
          <div className="tiq-card">No notifications found.</div>
        ) : (
          items.map((n: any) => (
            <div
              key={n.id}
              className="tiq-card"
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 14,
                opacity: n.is_read ? 0.72 : 1,
                borderLeft: n.is_read ? "4px solid var(--border-strong)" : "4px solid var(--accent-primary)",
              }}
            >
              <div>
                <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 4 }}>
                  <StatusBadge value={n.severity} />
                  <strong>{n.title}</strong>
                  {n.zone_name && <span style={{ fontSize: "0.78rem", color: "var(--text-muted)" }}>· {n.zone_name}</span>}
                </div>
                <div style={{ fontSize: "0.86rem", color: "var(--text-secondary)" }}>{n.message}</div>
              </div>
              {!n.is_read && (
                <button type="button" className="tiq-btn tiq-btn-secondary tiq-btn-sm" onClick={() => markReadMutation.mutate(n.id)}>
                  Mark Read
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
};
