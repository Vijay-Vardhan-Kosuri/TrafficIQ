import { useEffect, useRef, useState } from "react";
import { useQueryClient } from "@tanstack/react-query";

const WS_URL = import.meta.env.VITE_WS_BASE_URL || "ws://127.0.0.1:8000/ws";

export function useTrafficWebSocket(enabled: boolean) {
  const [connected, setConnected] = useState(false);
  const [lastEvent, setLastEvent] = useState<{ type: string; data?: Record<string, unknown> } | null>(null);
  const queryClient = useQueryClient();
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!enabled) return;

    let active = true;
    let reconnectTimer: number | undefined;

    const connect = () => {
      try {
        const ws = new WebSocket(`${WS_URL}/traffic/`);
        wsRef.current = ws;

        ws.onopen = () => {
          if (active) setConnected(true);
        };

        ws.onmessage = (event) => {
          try {
            const payload = JSON.parse(event.data);
            setLastEvent(payload);
            if (payload.type === "job_completed" || payload.type === "job_progress") {
              queryClient.invalidateQueries({ queryKey: ["video-jobs"] });
              queryClient.invalidateQueries({ queryKey: ["dashboard-overview"] });
              queryClient.invalidateQueries({ queryKey: ["detections"] });
              queryClient.invalidateQueries({ queryKey: ["density"] });
              queryClient.invalidateQueries({ queryKey: ["congestion"] });
            }
          } catch {
            // ignore non-JSON frames
          }
        };

        ws.onclose = () => {
          if (active) {
            setConnected(false);
            reconnectTimer = window.setTimeout(connect, 5000);
          }
        };

        ws.onerror = () => {
          ws.close();
        };
      } catch {
        // ignore connection errors when offline
      }
    };

    connect();

    return () => {
      active = false;
      if (reconnectTimer) window.clearTimeout(reconnectTimer);
      wsRef.current?.close();
    };
  }, [enabled, queryClient]);

  return { connected, lastEvent };
}
