"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api } from "@/lib/api-client";

interface EnterButtonProps {
  courseCode: string;
  sceneId: string;
}

export function EnterButton({ courseCode, sceneId }: EnterButtonProps) {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  async function handleEnter() {
    setLoading(true);
    setMessage(null);
    try {
      const session = await api.createSession(courseCode, sceneId);

      if (sceneId === "main_tower") {
        router.push(`/tower?course=${encodeURIComponent(courseCode)}`);
        return;
      }

      setMessage(
        `Session ready — open Unity Bootstrap and enter ${session.unity_scene_name}. Token expires soon.`,
      );
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Failed to create session");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <button
        type="button"
        onClick={handleEnter}
        disabled={loading}
        className="w-full rounded-lg bg-gradient-to-r from-campus-accent to-campus-glow px-4 py-2 text-sm font-semibold text-white transition hover:opacity-90 disabled:opacity-50"
      >
        {loading ? "Creating session…" : "Enter →"}
      </button>
      {message && (
        <p className="mt-2 text-xs text-slate-400">{message}</p>
      )}
    </div>
  );
}
