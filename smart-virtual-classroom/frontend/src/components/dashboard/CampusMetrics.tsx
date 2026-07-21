import { CAMPUS_METRICS } from "@/lib/constants";

function MetricCard({
  label,
  value,
  sub,
}: {
  label: string;
  value: string | number;
  sub: string;
}) {
  return (
    <div className="rounded-2xl border border-border bg-bg-surface px-6 py-5">
      <p className="text-sm text-text-sec">{label}</p>
      <p className="mt-2 text-4xl font-bold tracking-tight text-text-pri">{value}</p>
      <p className="mt-1 text-sm text-teal">{sub}</p>
    </div>
  );
}

export function CampusMetrics() {
  const m = CAMPUS_METRICS;
  return (
    <div className="grid gap-4 sm:grid-cols-3">
      <MetricCard
        label="Students online"
        value={m.studentsOnline}
        sub={`↑ ${m.studentsDelta} from yesterday`}
      />
      <MetricCard
        label="Active sessions"
        value={m.activeSessions}
        sub={`${m.labsRunning} labs running`}
      />
      <MetricCard
        label="AI queries today"
        value={m.aiQueries}
        sub={`Avg ${m.aiResponseAvg} response`}
      />
    </div>
  );
}

export default CampusMetrics;
