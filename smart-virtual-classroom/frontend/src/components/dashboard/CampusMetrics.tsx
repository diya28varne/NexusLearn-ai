import { Users, Activity, MessageSquare, type LucideIcon } from "lucide-react";
import { CAMPUS_METRICS } from "@/lib/constants";

function MetricCard({
  label,
  value,
  sub,
  icon: Icon,
  iconColor,
}: {
  label: string;
  value: string | number;
  sub: string;
  icon: LucideIcon;
  iconColor: string;
}) {
  return (
    <div className="rounded-2xl border border-border bg-bg-surface px-6 py-5">
      <div className="flex items-center justify-between">
        <p className="text-sm text-text-sec">{label}</p>
        <div className={`flex h-9 w-9 items-center justify-center rounded-lg bg-bg-raised ${iconColor}`}>
          <Icon className="h-4 w-4" />
        </div>
      </div>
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
        icon={Users}
        iconColor="text-teal"
      />
      <MetricCard
        label="Active sessions"
        value={m.activeSessions}
        sub={`${m.labsRunning} labs running`}
        icon={Activity}
        iconColor="text-purple-lt"
      />
      <MetricCard
        label="AI queries today"
        value={m.aiQueries}
        sub={`Avg ${m.aiResponseAvg} response`}
        icon={MessageSquare}
        iconColor="text-amber"
      />
    </div>
  );
}

export default CampusMetrics;
