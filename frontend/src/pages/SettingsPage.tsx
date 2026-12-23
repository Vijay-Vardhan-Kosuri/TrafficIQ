import React, { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { PermissionGate } from "@/components/common/PermissionGate";
import { api } from "@/services/api";

export const SettingsPage: React.FC = () => {
  const queryClient = useQueryClient();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [jsonText, setJsonText] = useState("");
  const [message, setMessage] = useState("");

  const { data } = useQuery({
    queryKey: ["system-settings"],
    queryFn: async () => (await api.get("/settings/")).data,
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, value }: { id: string; value: Record<string, unknown> }) =>
      api.patch(`/settings/${id}/`, { value }),
    onSuccess: () => {
      setEditingId(null);
      setMessage("Configuration saved.");
      queryClient.invalidateQueries({ queryKey: ["system-settings"] });
    },
  });

  const settings = data?.results || [];

  return (
    <div>
      <div className="tiq-page-header">
        <div>
          <h1 className="tiq-page-title">System Settings</h1>
          <p className="tiq-page-subtitle">Manage traffic density thresholds, congestion rules, signal constraints, and retention policies.</p>
        </div>
      </div>

      {message && <div style={{ marginBottom: 14, color: "var(--accent-sage)", fontWeight: 600 }}>{message}</div>}

      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        {settings.map((s: any) => (
          <div key={s.id} className="tiq-card">
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
              <div>
                <strong style={{ fontFamily: "var(--font-mono)" }}>{s.key}</strong>{" "}
                <span className="tiq-badge tiq-badge-neutral">{s.category}</span>
              </div>
              <PermissionGate permission="settings.manage">
                <button
                  type="button"
                  className="tiq-btn tiq-btn-secondary tiq-btn-sm"
                  onClick={() => {
                    setEditingId(s.id);
                    setJsonText(JSON.stringify(s.value, null, 2));
                  }}
                >
                  Edit
                </button>
              </PermissionGate>
            </div>
            <p style={{ margin: "0 0 10px", fontSize: "0.84rem", color: "var(--text-secondary)" }}>{s.description}</p>
            {editingId === s.id ? (
              <div>
                <textarea className="tiq-textarea" rows={4} value={jsonText} onChange={(e) => setJsonText(e.target.value)} style={{ fontFamily: "var(--font-mono)" }} />
                <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
                  <button
                    type="button"
                    className="tiq-btn tiq-btn-primary tiq-btn-sm"
                    onClick={() => {
                      try {
                        updateMutation.mutate({ id: s.id, value: JSON.parse(jsonText) });
                      } catch {
                        setMessage("Invalid JSON format.");
                      }
                    }}
                  >
                    Save
                  </button>
                  <button type="button" className="tiq-btn tiq-btn-secondary tiq-btn-sm" onClick={() => setEditingId(null)}>Cancel</button>
                </div>
              </div>
            ) : (
              <pre style={{ margin: 0, padding: 10, borderRadius: 6, backgroundColor: "var(--bg-canvas)", fontSize: "0.8rem", overflowX: "auto" }}>
                {JSON.stringify(s.value, null, 2)}
              </pre>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
