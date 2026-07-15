import type { AnalyticsOverview } from "@/types/api";

interface MetricsPanelProps {
  overview: AnalyticsOverview;
  onlineCount?: number;
}

function MetricCard({
  label,
  value,
  delta,
  suffix,
}: {
  label: string;
  value: string | number;
  delta?: number;
  suffix?: string;
}) {
  return (
    <div className="rounded-xl border border-white/10 bg-campus-card p-5">
      <p className="text-xs uppercase tracking-wide text-slate-400">{label}</p>
      <p className="mt-2 text-3xl font-bold text-white">
        {value}
        {suffix && (
          <span className="ml-1 text-base font-normal text-slate-400">
            {suffix}
          </span>
        )}
      </p>
      {delta !== undefined && (
        <p
          className={`mt-1 text-sm ${delta >= 0 ? "text-campus-success" : "text-red-400"}`}
        >
          {delta >= 0 ? "+" : ""}
          {delta} vs yesterday
        </p>
      )}
    </div>
  );
}

export function MetricsPanel({ overview, onlineCount }: MetricsPanelProps) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
      <MetricCard
        label="Students Online"
        value={onlineCount ?? overview.students_online}
        delta={overview.students_online_delta}
      />
      <MetricCard label="Active Sessions" value={overview.active_sessions} />
      <MetricCard label="Labs Running" value={overview.labs_running} />
      <MetricCard label="AI Queries Today" value={overview.ai_queries_today} />
      <MetricCard
        label="AI Avg Latency"
        value={overview.ai_avg_latency_seconds}
        suffix="s"
      />
      <MetricCard
        label="Campus Status"
        value="Live"
      />
    </div>
  );
}
