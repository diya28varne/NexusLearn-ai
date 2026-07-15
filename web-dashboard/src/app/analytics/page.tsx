import { Header } from "@/components/Header";
import { api } from "@/lib/api-client";

export default async function AnalyticsPage() {
  let points: { hour: string; query_count: number; avg_latency_ms: number }[] = [];
  let error: string | null = null;

  try {
    const data = await api.getAIPerformance(24);
    points = data.points;
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load analytics";
  }

  const maxQueries = Math.max(...points.map((p) => p.query_count), 1);

  return (
    <>
      <Header />
      <main className="mx-auto max-w-7xl px-6 py-8">
        <h2 className="text-2xl font-semibold text-white">AI Performance</h2>
        <p className="mt-1 text-sm text-slate-400">
          Query volume and latency over the last 24 hours
        </p>

        {error && (
          <p className="mt-4 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
            {error}. Ensure the backend is running at{" "}
            {process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1"}.
          </p>
        )}

        <div className="mt-8 space-y-3">
          {points.length === 0 && !error && (
            <p className="text-sm text-slate-400">No AI activity recorded yet.</p>
          )}
          {points.map((point) => (
            <div
              key={point.hour}
              className="flex items-center gap-4 rounded-lg border border-white/10 bg-campus-card px-4 py-3"
            >
              <span className="w-36 shrink-0 text-xs text-slate-400">
                {new Date(point.hour).toLocaleString(undefined, {
                  month: "short",
                  day: "numeric",
                  hour: "2-digit",
                })}
              </span>
              <div className="flex-1">
                <div className="h-3 overflow-hidden rounded-full bg-slate-800">
                  <div
                    className="h-full rounded-full bg-campus-accent"
                    style={{
                      width: `${(point.query_count / maxQueries) * 100}%`,
                    }}
                  />
                </div>
              </div>
              <span className="w-24 text-right text-sm text-white">
                {point.query_count} queries
              </span>
              <span className="w-20 text-right text-xs text-slate-400">
                {Math.round(point.avg_latency_ms)} ms
              </span>
            </div>
          ))}
        </div>
      </main>
    </>
  );
}
