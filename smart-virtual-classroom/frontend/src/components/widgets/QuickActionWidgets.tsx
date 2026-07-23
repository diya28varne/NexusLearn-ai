import { useNavigate } from "react-router-dom";
import {
  BarChart3,
  Beaker,
  Bot,
  Crown,
  Map,
  Sparkles,
  Target,
  Trophy,
} from "lucide-react";
import { DEMO_GAMIFICATION } from "@/data/gamification";
import { cn } from "@/lib/utils";

const ACTIONS = [
  {
    id: "tower",
    label: "Main Tower",
    sub: "Quest map",
    icon: Crown,
    route: "/tower",
    color: "text-purple-lt",
    bg: "bg-purple/15 border-purple/30",
  },
  {
    id: "tutor",
    label: "AI Tutor",
    sub: "Ask anything",
    icon: Bot,
    route: "/tutor",
    color: "text-teal",
    bg: "bg-teal/15 border-teal/30",
  },
  {
    id: "labs",
    label: "Labs",
    sub: "Train skills",
    icon: Beaker,
    route: "/labs",
    color: "text-amber",
    bg: "bg-amber/15 border-amber/30",
  },
  {
    id: "analytics",
    label: "Stats",
    sub: "Track growth",
    icon: BarChart3,
    route: "/analytics",
    color: "text-coral",
    bg: "bg-coral/15 border-coral/30",
  },
] as const;

function StatPill({
  icon: Icon,
  label,
  value,
  accent,
}: {
  icon: typeof Trophy;
  label: string;
  value: string | number;
  accent: string;
}) {
  return (
    <div className="flex items-center gap-2 rounded-xl border border-border bg-bg-deep/50 px-3 py-2">
      <Icon className={cn("h-4 w-4 shrink-0", accent)} />
      <div>
        <p className="text-[9px] font-bold uppercase tracking-wider text-text-muted">{label}</p>
        <p className="text-sm font-bold text-text-pri">{value}</p>
      </div>
    </div>
  );
}

export function QuickActionWidgets() {
  const navigate = useNavigate();
  const stats = DEMO_GAMIFICATION;

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
        {ACTIONS.map(({ id, label, sub, icon: Icon, route, color, bg }) => (
          <button
            key={id}
            type="button"
            onClick={() => navigate(route)}
            className={cn(
              "flex flex-col items-start rounded-xl border p-3 text-left transition-all hover:scale-[1.02] hover:glow-purple",
              bg,
            )}
          >
            <Icon className={cn("h-6 w-6", color)} />
            <p className="mt-2 text-sm font-semibold text-text-pri">{label}</p>
            <p className="text-[10px] text-text-muted">{sub}</p>
          </button>
        ))}
      </div>

      <div className="flex flex-wrap gap-2">
        <StatPill icon={Trophy} label="Level" value={stats.level} accent="text-purple-lt" />
        <StatPill icon={Sparkles} label="XP" value={stats.totalXp.toLocaleString()} accent="text-amber" />
        <StatPill icon={Target} label="Quests today" value={stats.questsClearedToday} accent="text-teal" />
        <StatPill icon={Map} label="Focus" value={`${stats.focusScore}%`} accent="text-coral" />
      </div>
    </div>
  );
}

export default QuickActionWidgets;
