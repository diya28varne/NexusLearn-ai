import { Header } from "@/components/Header";
import { api } from "@/lib/api-client";
import type { DigitalTwin, TwinHistory } from "@/types/twin";

const DIMENSION_LABELS: Record<string, string> = {
  learning_speed: "Learning Speed",
  focus_level: "Focus Level",
  memory_retention: "Memory Retention",
  confidence_level: "Confidence",
  attendance_rate: "Attendance",
  coding_ability: "Coding Ability",
  communication_skills: "Communication",
  interview_readiness: "Interview Readiness",
};

export default async function TwinPage() {
  let twin: DigitalTwin | null = null;
  let history: TwinHistory = { course_code: "CS301", snapshots: [] };
  let error: string | null = null;

  try {
    [twin, history] = await Promise.all([
      api.getTwin("CS301"),
      api.getTwinHistory("CS301", 30),
    ]);
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load digital twin";
  }

  const maxHistoryScore = Math.max(
    ...history.snapshots.map((s) => s.knowledge_score),
    0.01,
  );

  return (
    <>
      <Header />
      <main className="mx-auto max-w-7xl px-6 py-8">
        <h2 className="text-2xl font-semibold text-white">Digital Twin</h2>
        <p className="mt-1 text-sm text-slate-400">
          Your living learner profile — knowledge, behavior, and career signals
        </p>

        {error && (
          <div className="mt-6 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
            {error}
          </div>
        )}

        {twin && (
          <div className="mt-8 grid gap-6 lg:grid-cols-2">
            <section className="rounded-xl border border-white/10 bg-campus-card p-6">
              <h3 className="text-lg font-medium text-white">Overview</h3>
              <div className="mt-4 grid grid-cols-2 gap-4">
                <div className="rounded-lg bg-campus-bg/60 px-4 py-3">
                  <p className="text-xs text-slate-400">Knowledge Score</p>
                  <p className="text-2xl font-semibold text-campus-accent">
                    {Math.round(twin.knowledge_score * 100)}%
                  </p>
                </div>
                <div className="rounded-lg bg-campus-bg/60 px-4 py-3">
                  <p className="text-xs text-slate-400">Learning Style</p>
                  <p className="text-lg font-medium capitalize text-white">
                    {twin.dimensions.learning_style}
                  </p>
                </div>
                <div className="rounded-lg bg-campus-bg/60 px-4 py-3">
                  <p className="text-xs text-slate-400">Career Goal</p>
                  <p className="text-sm font-medium text-white">
                    {twin.dimensions.career_goal || "Not set"}
                  </p>
                </div>
                <div className="rounded-lg bg-campus-bg/60 px-4 py-3">
                  <p className="text-xs text-slate-400">Twin Version</p>
                  <p className="text-lg font-medium text-white">v{twin.version}</p>
                </div>
              </div>
            </section>

            <section className="rounded-xl border border-white/10 bg-campus-card p-6">
              <h3 className="text-lg font-medium text-white">Learning Curve</h3>
              <p className="mt-1 text-xs text-slate-400">Knowledge score over time</p>
              <div className="mt-4 space-y-2">
                {history.snapshots.length === 0 ? (
                  <p className="text-sm text-slate-500">No history yet — complete a quiz to start.</p>
                ) : (
                  history.snapshots.map((snap) => (
                    <div key={snap.date} className="flex items-center gap-3">
                      <span className="w-20 shrink-0 text-xs text-slate-400">{snap.date}</span>
                      <div className="h-2 flex-1 overflow-hidden rounded-full bg-slate-800">
                        <div
                          className="h-full rounded-full bg-campus-glow"
                          style={{
                            width: `${(snap.knowledge_score / maxHistoryScore) * 100}%`,
                          }}
                        />
                      </div>
                      <span className="w-10 text-right text-xs text-slate-300">
                        {Math.round(snap.knowledge_score * 100)}
                      </span>
                    </div>
                  ))
                )}
              </div>
            </section>

            <section className="rounded-xl border border-white/10 bg-campus-card p-6 lg:col-span-2">
              <h3 className="text-lg font-medium text-white">Twin Dimensions</h3>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                {Object.entries(DIMENSION_LABELS).map(([key, label]) => {
                  const value = twin.dimensions[key as keyof typeof twin.dimensions];
                  const num = typeof value === "number" ? value : 0;
                  return (
                    <div key={key} className="rounded-lg bg-campus-bg/60 px-4 py-3">
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-slate-300">{label}</span>
                        <span className="text-white">{Math.round(num * 100)}%</span>
                      </div>
                      <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-800">
                        <div
                          className="h-full rounded-full bg-campus-accent"
                          style={{ width: `${num * 100}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </section>

            <section className="rounded-xl border border-white/10 bg-campus-card p-6 lg:col-span-2">
              <h3 className="text-lg font-medium text-white">Topic Mastery</h3>
              <div className="mt-4 space-y-3">
                {Object.keys(twin.topic_mastery).length === 0 ? (
                  <p className="text-sm text-slate-500">No topics tracked yet.</p>
                ) : (
                  Object.entries(twin.topic_mastery).map(([topic, data]) => (
                    <div key={topic} className="rounded-lg bg-campus-bg/60 px-4 py-3">
                      <div className="flex items-center justify-between">
                        <span className="text-sm text-white">{topic}</span>
                        <span
                          className={`text-xs ${
                            data.score < 0.5 ? "text-campus-warn" : "text-campus-success"
                          }`}
                        >
                          {Math.round(data.score * 100)}%
                          {data.score < 0.5 ? " · review" : ""}
                        </span>
                      </div>
                      <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-800">
                        <div
                          className={`h-full rounded-full ${
                            data.score < 0.5 ? "bg-campus-warn" : "bg-campus-success"
                          }`}
                          style={{ width: `${data.score * 100}%` }}
                        />
                      </div>
                    </div>
                  ))
                )}
              </div>
            </section>
          </div>
        )}
      </main>
    </>
  );
}
