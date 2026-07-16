import { useCallback, useRef, useState } from "react";
import { useAppStore } from "@/store/useAppStore";
import type { ChatMessage } from "@/types";
import { uid } from "@/lib/utils";

interface StreamChatOptions {
  subject?: string;
  studentName?: string;
  weakTopics?: string[];
  onToken?: (token: string) => void;
  onDone?: () => void;
  onError?: (error: string) => void;
}

interface UseAITutorReturn {
  streaming: boolean;
  error: string | null;
  sendMessage: (message: string, options?: StreamChatOptions) => Promise<void>;
  generateQuiz: (topic: string, difficulty?: string) => Promise<unknown>;
  summarizeNotes: (transcript: ChatMessage[]) => Promise<{ notes: string }>;
}

export function useAITutor(): UseAITutorReturn {
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  const { subject, user, chatHistory, addMessage } = useAppStore();

  const sendMessage = useCallback(
    async (message: string, options: StreamChatOptions = {}) => {
      const trimmed = message.trim();
      if (!trimmed || streaming) return;

      const activeSubject = options.subject ?? subject;
      const history = chatHistory[activeSubject] ?? [];

      const userMsg: ChatMessage = {
        id: uid(),
        role: "user",
        content: trimmed,
        timestamp: new Date().toISOString(),
      };
      addMessage(activeSubject, userMsg);

      const assistantId = uid();
      let assistantContent = "";

      setStreaming(true);
      setError(null);
      abortRef.current = new AbortController();

      try {
        const token = localStorage.getItem("vc_token") ?? "dev-token";
        const res = await fetch("/api/ai/chat", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            message: trimmed,
            subject: activeSubject,
            history: history.map(({ role, content }) => ({ role, content })),
            studentName: options.studentName ?? user?.name ?? "Student",
            weakTopics: options.weakTopics ?? [],
          }),
          signal: abortRef.current.signal,
        });

        if (!res.ok) {
          throw new Error(await res.text());
        }

        const reader = res.body?.getReader();
        if (!reader) throw new Error("No response stream");

        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() ?? "";

          for (const line of lines) {
            if (!line.startsWith("data: ")) continue;
            const data = line.slice(6).trim();
            if (data === "[DONE]") continue;

            try {
              const parsed = JSON.parse(data) as { text?: string; error?: string };
              if (parsed.error) throw new Error(parsed.error);
              if (parsed.text) {
                assistantContent += parsed.text;
                options.onToken?.(parsed.text);
              }
            } catch (parseErr) {
              if (parseErr instanceof Error && parseErr.message !== "Unexpected end of JSON input") {
                throw parseErr;
              }
            }
          }
        }

        const assistantMsg: ChatMessage = {
          id: assistantId,
          role: "assistant",
          content: assistantContent || "I couldn't generate a response. Please try again.",
          timestamp: new Date().toISOString(),
        };
        addMessage(activeSubject, assistantMsg);
        options.onDone?.();
      } catch (err) {
        const msg = err instanceof Error ? err.message : "Chat failed";
        if (msg !== "The user aborted a request.") {
          setError(msg);
          options.onError?.(msg);
        }
      } finally {
        setStreaming(false);
        abortRef.current = null;
      }
    },
    [streaming, subject, user, chatHistory, addMessage],
  );

  const generateQuiz = useCallback(
    async (topic: string, difficulty = "medium") => {
      const token = localStorage.getItem("vc_token") ?? "dev-token";
      const res = await fetch("/api/ai/quiz", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ subject, topic, difficulty, questionCount: 5 }),
      });
      if (!res.ok) throw new Error(await res.text());
      return res.json();
    },
    [subject],
  );

  const summarizeNotes = useCallback(
    async (transcript: ChatMessage[]) => {
      const token = localStorage.getItem("vc_token") ?? "dev-token";
      const res = await fetch("/api/ai/notes", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          subject,
          transcript: transcript.map(({ role, content }) => ({ role, content })),
        }),
      });
      if (!res.ok) throw new Error(await res.text());
      return res.json() as Promise<{ notes: string }>;
    },
    [subject],
  );

  return { streaming, error, sendMessage, generateQuiz, summarizeNotes };
}

export default useAITutor;
