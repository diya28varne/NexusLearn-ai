import { useCallback, useEffect, useRef, useState } from "react";
import { getWsUrl } from "@/lib/api";
import type { ClassroomQuestion, Participant, WhiteboardStroke } from "@/types";

type WsMessageType =
  | "presence"
  | "whiteboard_stroke"
  | "qa"
  | "raise_hand"
  | "pong"
  | "error"
  | "message";

export interface WsMessage {
  type: WsMessageType | string;
  payload: Record<string, unknown>;
  sender_id?: string;
  timestamp?: string;
}

interface UseWebSocketOptions {
  roomId: string;
  studentId: string;
  studentName?: string;
  onStroke?: (stroke: WhiteboardStroke) => void;
  onQuestion?: (question: ClassroomQuestion) => void;
  onPresence?: (participants: Participant[]) => void;
  enabled?: boolean;
}

interface UseWebSocketReturn {
  connected: boolean;
  participants: Participant[];
  sendStroke: (stroke: WhiteboardStroke) => void;
  sendQuestion: (text: string) => void;
  raiseHand: (raised: boolean) => void;
  send: (type: string, payload: Record<string, unknown>) => void;
}

export function useWebSocket({
  roomId,
  studentId,
  studentName,
  onStroke,
  onQuestion,
  onPresence,
  enabled = true,
}: UseWebSocketOptions): UseWebSocketReturn {
  const [connected, setConnected] = useState(false);
  const [participants, setParticipants] = useState<Participant[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const pingRef = useRef<number | null>(null);
  const callbacksRef = useRef({ onStroke, onQuestion, onPresence });
  callbacksRef.current = { onStroke, onQuestion, onPresence };

  const send = useCallback((type: string, payload: Record<string, unknown>) => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type, payload }));
    }
  }, []);

  useEffect(() => {
    if (!enabled || !roomId || !studentId) return;

    const url = getWsUrl(roomId, studentId);
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onopen = () => {
      setConnected(true);
      if (studentName) {
        send("presence", { name: studentName });
      }
      pingRef.current = window.setInterval(() => send("ping", {}), 25000);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data as string) as WsMessage;
        const { type, payload } = data;

        if (type === "presence") {
          const list = (payload.participants as Participant[]) ?? [];
          setParticipants(list);
          callbacksRef.current.onPresence?.(list);
        }

        if (type === "whiteboard_stroke") {
          callbacksRef.current.onStroke?.(payload as unknown as WhiteboardStroke);
        }

        if (type === "qa") {
          callbacksRef.current.onQuestion?.(payload as unknown as ClassroomQuestion);
        }

        if (type === "raise_hand") {
          const sid = payload.studentId as string;
          const raised = payload.raised as boolean;
          setParticipants((prev) =>
            prev.map((p) => (p.id === sid ? { ...p, handRaised: raised } : p)),
          );
        }
      } catch {
        /* ignore malformed messages */
      }
    };

    ws.onclose = () => {
      setConnected(false);
      if (pingRef.current) clearInterval(pingRef.current);
    };

    ws.onerror = () => setConnected(false);

    return () => {
      if (pingRef.current) clearInterval(pingRef.current);
      ws.close();
    };
  }, [roomId, studentId, studentName, enabled, send]);

  const sendStroke = useCallback(
    (stroke: WhiteboardStroke) => send("whiteboard_stroke", stroke as unknown as Record<string, unknown>),
    [send],
  );

  const sendQuestion = useCallback(
    (text: string) => {
      send("qa", {
        id: crypto.randomUUID(),
        author: studentName ?? "Student",
        text,
        pinned: false,
        timestamp: new Date().toISOString(),
      });
    },
    [send, studentName],
  );

  const raiseHand = useCallback(
    (raised: boolean) => send("raise_hand", { raised }),
    [send],
  );

  return { connected, participants, sendStroke, sendQuestion, raiseHand, send };
}

export default useWebSocket;
