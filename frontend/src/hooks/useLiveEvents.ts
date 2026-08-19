import { useEffect, useRef, useState } from "react";

import { liveWebSocketUrl } from "../services/api";
import type { GameEvent } from "../types/events";

export function useLiveEvents(onEvent?: (event: GameEvent) => void) {
  const [connected, setConnected] = useState(false);
  const [events, setEvents] = useState<GameEvent[]>([]);
  const handlerRef = useRef(onEvent);
  const retryRef = useRef<number | null>(null);
  const socketRef = useRef<WebSocket | null>(null);
  handlerRef.current = onEvent;

  useEffect(() => {
    let disposed = false;

    function connect() {
      const socket = new WebSocket(liveWebSocketUrl());
      socketRef.current = socket;

      socket.addEventListener("open", () => setConnected(true));
      socket.addEventListener("close", () => {
        setConnected(false);
        if (!disposed) {
          retryRef.current = window.setTimeout(connect, 1500);
        }
      });
      socket.addEventListener("message", (message) => {
        const event = JSON.parse(message.data) as GameEvent;
        setEvents((current) => [event, ...current].slice(0, 30));
        handlerRef.current?.(event);
      });
    }

    connect();

    return () => {
      disposed = true;
      if (retryRef.current) {
        window.clearTimeout(retryRef.current);
      }
      socketRef.current?.close();
    };
  }, []);

  return { connected, events };
}
