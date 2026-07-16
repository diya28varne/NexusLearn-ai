import { useCallback, useEffect, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import Prism from "prismjs";
import "prismjs/components/prism-python";
import "prismjs/components/prism-javascript";
import "prismjs/themes/prism-tomorrow.css";
import {
  Mic,
  MicOff,
  Volume2,
  VolumeX,
  Send,
  Sparkles,
  FileText,
  Loader2,
} from "lucide-react";
import { toast } from "sonner";
import { useAppStore } from "@/store/useAppStore";
import { useAITutor } from "@/hooks/useAITutor";
import { useSpeech } from "@/hooks/useSpeech";
import { SUGGESTED_QUESTIONS } from "@/lib/constants";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import type { ChatMessage } from "@/types";

interface AITutorProps {
  compact?: boolean;
  labContext?: string;
}

function CodeBlock({ className, children }: { className?: string; children?: React.ReactNode }) {
  const ref = useRef<HTMLElement>(null);
  const lang = className?.replace("language-", "") ?? "python";

  useEffect(() => {
    if (ref.current) Prism.highlightElement(ref.current);
  }, [children]);

  return (
    <pre className="my-2 overflow-x-auto rounded-lg border border-border bg-bg-deep p-3 text-sm">
      <code ref={ref} className={`language-${lang}`}>
        {String(children).replace(/\n$/, "")}
      </code>
    </pre>
  );
}

function TypingIndicator() {
  return (
    <div className="flex items-center gap-1 px-4 py-3">
      {[0, 1, 2].map((i) => (
        <span
          key={i}
          className="h-2 w-2 animate-bounce rounded-full bg-purple-lt"
          style={{ animationDelay: `${i * 0.15}s` }}
        />
      ))}
    </div>
  );
}

export function AITutor({ compact = false, labContext }: AITutorProps) {
  const { subject, voiceOutput, setVoiceOutput, chatHistory } = useAppStore();
  const { streaming, sendMessage, generateQuiz, summarizeNotes } = useAITutor();
  const { listening, transcript, startListening, stopListening, speak, speaking } = useSpeech();

  const [input, setInput] = useState("");
  const [streamBuffer, setStreamBuffer] = useState("");
  const bottomRef = useRef<HTMLDivElement>(null);
  const messages = chatHistory[subject] ?? [];

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, streamBuffer, streaming]);

  useEffect(() => {
    if (transcript) setInput(transcript);
  }, [transcript]);

  const handleSend = useCallback(
    async (text?: string) => {
      const msg = (text ?? input).trim();
      if (!msg) return;
      setInput("");
      setStreamBuffer("");

      await sendMessage(labContext ? `[Lab context: ${labContext}] ${msg}` : msg, {
        onToken: (token) => setStreamBuffer((prev) => prev + token),
        onDone: () => setStreamBuffer(""),
      });
    },
    [input, sendMessage, labContext],
  );

  useEffect(() => {
    const last = messages[messages.length - 1];
    if (voiceOutput && last?.role === "assistant" && !streaming) {
      speak(last.content);
    }
  }, [messages, voiceOutput, streaming, speak]);

  const handleQuiz = async () => {
    try {
      const quiz = await generateQuiz(subject);
      toast.success(`Generated ${(quiz as { questions?: unknown[] }).questions?.length ?? 5} quiz questions!`);
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Quiz generation failed");
    }
  };

  const handleNotes = async () => {
    try {
      const result = await summarizeNotes(messages);
      const existing = JSON.parse(localStorage.getItem("vc_notes") ?? "[]") as {
        subject: string;
        content: string;
        date: string;
      }[];
      existing.unshift({
        subject,
        content: result.notes,
        date: new Date().toISOString(),
      });
      localStorage.setItem("vc_notes", JSON.stringify(existing.slice(0, 20)));
      toast.success("Study notes saved!");
    } catch (err) {
      toast.error(err instanceof Error ? err.message : "Notes generation failed");
    }
  };

  return (
    <div
      className={cn(
        "flex flex-col bg-bg-surface",
        compact ? "h-[420px] rounded-xl border border-border" : "h-full min-h-[calc(100vh-7rem)]",
      )}
    >
      {!compact && (
        <div className="flex items-center justify-between border-b border-border px-5 py-4">
          <div>
            <h1 className="text-lg font-semibold">AI Tutor</h1>
            <p className="text-sm text-text-sec">{subject}</p>
          </div>
          <div className="flex gap-2">
            <Button variant="secondary" size="sm" onClick={handleQuiz} disabled={streaming}>
              <Sparkles className="h-4 w-4" />
              Generate Quiz
            </Button>
            <Button variant="secondary" size="sm" onClick={handleNotes} disabled={streaming || !messages.length}>
              <FileText className="h-4 w-4" />
              Save Notes
            </Button>
          </div>
        </div>
      )}

      <div className="flex-1 space-y-3 overflow-y-auto p-4">
        {messages.length === 0 && !streaming && (
          <div className="flex h-full flex-col items-center justify-center text-center text-text-sec">
            <Sparkles className="mb-3 h-10 w-10 text-purple-lt" />
            <p>Ask me anything about {subject}</p>
          </div>
        )}

        {messages.map((msg: ChatMessage) => (
          <div
            key={msg.id}
            className={cn("flex gap-3", msg.role === "user" ? "flex-row-reverse" : "flex-row")}
          >
            <div
              className={cn(
                "flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-xs font-semibold",
                msg.role === "user" ? "bg-purple/30 text-purple-lt" : "bg-teal/20 text-teal",
              )}
            >
              {msg.role === "user" ? "You" : "AI"}
            </div>
            <div
              className={cn(
                "max-w-[80%] rounded-xl px-4 py-3 text-sm prose prose-invert prose-sm",
                msg.role === "user"
                  ? "bg-[#2d2a4a] text-text-pri"
                  : "bg-bg-raised text-text-pri border border-border",
              )}
            >
              {msg.role === "assistant" ? (
                <ReactMarkdown components={{ code: CodeBlock as never }}>{msg.content}</ReactMarkdown>
              ) : (
                msg.content
              )}
            </div>
          </div>
        ))}

        {streaming && streamBuffer && (
          <div className="flex gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-full bg-teal/20 text-xs text-teal">
              AI
            </div>
            <div className="max-w-[80%] rounded-xl border border-border bg-bg-raised px-4 py-3 text-sm prose prose-invert prose-sm">
              <ReactMarkdown components={{ code: CodeBlock as never }}>{streamBuffer}</ReactMarkdown>
            </div>
          </div>
        )}

        {streaming && !streamBuffer && <TypingIndicator />}
        <div ref={bottomRef} />
      </div>

      <div className="border-t border-border p-4">
        <div className="mb-2 flex flex-wrap gap-2">
          {SUGGESTED_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => handleSend(q)}
              className="rounded-full border border-border bg-bg-raised px-3 py-1 text-xs text-text-sec transition-colors hover:border-purple hover:text-purple-lt"
            >
              {q}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <Button
            variant={listening ? "destructive" : "ghost"}
            size="icon"
            onClick={listening ? stopListening : startListening}
            aria-label="Voice input"
          >
            {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
          </Button>

          <Button
            variant={voiceOutput ? "default" : "ghost"}
            size="icon"
            onClick={() => setVoiceOutput(!voiceOutput)}
            aria-label="Voice output"
          >
            {voiceOutput || speaking ? <Volume2 className="h-4 w-4" /> : <VolumeX className="h-4 w-4" />}
          </Button>

          <Input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask your AI tutor…"
            onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && handleSend()}
            disabled={streaming}
            className="flex-1"
          />

          <Button onClick={() => handleSend()} disabled={streaming || !input.trim()}>
            {streaming ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          </Button>
        </div>
      </div>
    </div>
  );
}

export default AITutor;
