"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api-client";
import type { AdaptiveNextResponse } from "@/types/adaptive";

export function AdaptiveNextWidget({ courseCode }: { courseCode: string }) {
  const [data, setData] = useState<AdaptiveNextResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    api
      .getAdaptiveNext(courseCode)
      .then((result) => {
        if (!cancelled) setData(result);
      })
      .catch((e) => {
        if (!cancelled) {
          setError(e instanceof Error ? e.message : "Failed to load recommendation");
        }
      });
    return () => {
      cancelled = true;
    };
  }, [courseCode]);

  if (error) {
    return (
      <section className="rounded-xl border border-white/10 bg-campus-card p-6">
        <h2 className="text-lg font-semibold text-white">Your Next Step</h2>
        <p className="mt-2 text-sm text-slate-400">{error}</p>
      </section>
    );
  }

  if (!data) {
    return (
      <section className="rounded-xl border border-white/10 bg-campus-card p-6">
        <h2 className="text-lg font-semibold text-white">Your Next Step</h2>
        <p className="mt-2 text-sm text-slate-400">Personalizing your path…</p>
      </section>
    );
  }

  const { primary, learning_style } = data;

  return (
    <section className="rounded-xl border border-campus-accent/30 bg-gradient-to-br from-campus-card to-campus-panel p-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs uppercase tracking-widest text-campus-accent">
            Adaptive Learning · {learning_style} style
          </p>
          <h2 className="mt-1 text-xl font-semibold text-white">{primary.title}</h2>
          <p className="mt-2 max-w-2xl text-sm text-slate-300">{primary.reason}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <span className="rounded-full bg-campus-accent/20 px-3 py-1 text-xs capitalize text-campus-accent">
            {primary.activity_type}
          </span>
          <span className="rounded-full bg-white/10 px-3 py-1 text-xs text-slate-300">
            ~{primary.estimated_minutes} min
          </span>
          {primary.scene_id && (
            <span className="rounded-full bg-white/10 px-3 py-1 text-xs text-slate-300">
              {primary.delivery_mode === "vr" ? "VR" : primary.scene_id.replace("_", " ")}
            </span>
          )}
        </div>
      </div>

      {data.alternates.length > 0 && (
        <div className="mt-4 border-t border-white/10 pt-4">
          <p className="text-xs text-slate-400">Alternates</p>
          <ul className="mt-2 space-y-1 text-sm text-slate-300">
            {data.alternates.map((alt) => (
              <li key={alt.node_key}>· {alt.title}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
