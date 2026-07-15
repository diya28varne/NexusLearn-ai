import { Header } from "@/components/Header";
import { api } from "@/lib/api-client";

export default async function ProgressPage() {
  let progress = {
    course_code: "CS301",
    weak_areas: [] as {
      topic: string;
      mastery_level: number;
      error_count: number;
      recommended_revision: boolean;
    }[],
    recent_quizzes: [] as {
      quiz_id: string;
      score_percent: number;
      taken_at: string;
    }[],
    recommendations: [] as {
      topic: string;
      reason: string;
      priority: string;
    }[],
  };
  let error: string | null = null;

  try {
    progress = await api.getProgress("CS301");
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load progress";
  }

  return (
    <>
      <Header />
      <main className="mx-auto max-w-7xl px-6 py-8">
        <h2 className="text-2xl font-semibold text-white">My Progress</h2>
        <p className="mt-1 text-sm text-slate-400">
          Weak areas and revision recommendations for {progress.course_code}
        </p>

        {error && (
          <p className="mt-4 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
            {error}
          </p>
        )}

        <div className="mt-8 grid gap-6 lg:grid-cols-2">
          <section className="rounded-xl border border-white/10 bg-campus-card p-6">
            <h3 className="font-semibold text-white">Weak Areas</h3>
            <ul className="mt-4 space-y-3">
              {progress.weak_areas.map((area) => (
                <li
                  key={area.topic}
                  className="flex items-center justify-between rounded-lg bg-campus-bg/60 px-4 py-3"
                >
                  <span className="text-sm text-slate-200">{area.topic}</span>
                  <span className="text-sm text-campus-warn">
                    {Math.round(area.mastery_level * 100)}% mastery
                  </span>
                </li>
              ))}
              {progress.weak_areas.length === 0 && (
                <li className="text-sm text-slate-400">
                  No weak areas recorded — complete a quiz in VR to get recommendations.
                </li>
              )}
            </ul>
          </section>

          <section className="rounded-xl border border-white/10 bg-campus-card p-6">
            <h3 className="font-semibold text-white">Revision Recommendations</h3>
            <ul className="mt-4 space-y-3">
              {progress.recommendations.map((rec) => (
                <li
                  key={rec.topic}
                  className="rounded-lg border border-white/5 bg-campus-bg/60 px-4 py-3"
                >
                  <p className="text-sm font-medium text-white">{rec.topic}</p>
                  <p className="mt-1 text-xs text-slate-400">{rec.reason}</p>
                  <span
                    className={`mt-2 inline-block rounded px-2 py-0.5 text-xs uppercase ${
                      rec.priority === "high"
                        ? "bg-red-500/20 text-red-300"
                        : "bg-campus-warn/20 text-campus-warn"
                    }`}
                  >
                    {rec.priority}
                  </span>
                </li>
              ))}
              {progress.recommendations.length === 0 && (
                <li className="text-sm text-slate-400">You are on track — keep learning!</li>
              )}
            </ul>
          </section>

          <section className="rounded-xl border border-white/10 bg-campus-card p-6 lg:col-span-2">
            <h3 className="font-semibold text-white">Recent Quizzes</h3>
            <ul className="mt-4 space-y-2">
              {progress.recent_quizzes.map((quiz) => (
                <li
                  key={quiz.quiz_id}
                  className="flex justify-between rounded-lg bg-campus-bg/60 px-4 py-3 text-sm"
                >
                  <span className="text-slate-300">{quiz.quiz_id}</span>
                  <span className="text-white">{quiz.score_percent}%</span>
                  <span className="text-slate-500">
                    {new Date(quiz.taken_at).toLocaleDateString()}
                  </span>
                </li>
              ))}
              {progress.recent_quizzes.length === 0 && (
                <li className="text-sm text-slate-400">No quiz results yet.</li>
              )}
            </ul>
          </section>
        </div>
      </main>
    </>
  );
}
