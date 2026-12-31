import { useEffect, useRef, useState } from "react";

export function useWebSocket<T = Record<string, unknown>>(
  path: string,
  onMessage?: (data: T) => void,
  enabled = true
) {
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const callbackRef = useRef(onMessage);
  callbackRef.current = onMessage;

  useEffect(() => {
    if (!enabled) return;
    const base = import.meta.env.VITE_WS_BASE_URL || `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws`;
    const url = `${base}${path}`;
    let ws: WebSocket;
    try {
      ws = new WebSocket(url);
      wsRef.current = ws;
      ws.onopen = () => setConnected(true);
      ws.onclose = () => setConnected(false);
      ws.onerror = () => setConnected(false);
      ws.onmessage = (evt) => {
        try {
          const parsed = JSON.parse(evt.data) as T;
          callbackRef.current?.(parsed);
        } catch {
          // ignore malformed frames
        }
      };
    } catch {
      setConnected(false);
    }

    return () => {
      if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
        wsRef.current.close();
      }
    };
  }, [path, enabled]);

  return { connected };
}
