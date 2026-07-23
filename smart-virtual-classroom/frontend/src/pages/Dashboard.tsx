import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight, Flame } from "lucide-react";
import { CAMPUS_LOCATIONS } from "@/lib/constants";
import { DEMO_GAMIFICATION } from "@/data/gamification";
import { CampusMetrics } from "@/components/dashboard/CampusMetrics";
import { CampusWidgetRow } from "@/components/widgets/CampusWidgetRow";
import { useAppStore } from "@/store/useAppStore";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export function Dashboard() {
  const navigate = useNavigate();
  const user = useAppStore((s) => s.user);
  const [selectedId, setSelectedId] = useState("main_tower");
  const selected = CAMPUS_LOCATIONS.find((l) => l.id === selectedId) ?? CAMPUS_LOCATIONS[0];
  const SelectedIcon = selected.lucideIcon;
  const firstName = user?.name?.split(" ")[0] ?? "Student";

  return (
    <div className="mx-auto max-w-6xl space-y-6 p-4 md:p-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-text-pri">Welcome back, {firstName}</h1>
          <p className="mt-1 flex items-center gap-2 text-sm text-text-sec">
            <Flame className="h-4 w-4 text-amber" />
            {DEMO_GAMIFICATION.streakDays}-day streak · Level {DEMO_GAMIFICATION.level}
          </p>
        </div>
      </div>

      <CampusWidgetRow />

      <div className="rounded-2xl border border-border bg-bg-surface/60 p-3 md:p-4">
        <p className="mb-3 text-xs font-bold uppercase tracking-[0.2em] text-text-muted">
          Campus Locations
        </p>
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4 md:gap-4">
          {CAMPUS_LOCATIONS.map((location) => {
            const active = location.id === selectedId;
            const Icon = location.lucideIcon;
            return (
              <button
                key={location.id}
                type="button"
                onClick={() => setSelectedId(location.id)}
                className={cn(
                  "group flex flex-col items-center justify-center rounded-xl border px-4 py-8 transition-all duration-200",
                  location.bgClass,
                  active
                    ? "border-purple/70 ring-1 ring-purple/40 glow-purple"
                    : cn(location.borderClass, "hover:border-purple/40"),
                )}
              >
                <div
                  className={cn(
                    "flex h-14 w-14 items-center justify-center rounded-2xl transition-transform group-hover:scale-110",
                    active ? "bg-purple/25" : "bg-bg-raised/80",
                  )}
                >
                  <Icon className={cn("h-7 w-7", active ? "text-purple-lt" : "text-text-sec")} />
                </div>
                <span className="mt-4 text-sm font-medium text-text-pri md:text-base">
                  {location.name}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-border bg-bg-surface px-5 py-4 md:px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-purple/20">
            <SelectedIcon className="h-5 w-5 text-purple-lt" />
          </div>
          <div>
            <h2 className="text-lg font-semibold text-text-pri">{selected.name}</h2>
            <span className="text-sm text-text-sec">{selected.subtitle}</span>
          </div>
        </div>
        <Button
          variant="outline"
          className="border-purple/50 bg-transparent hover:bg-purple/10"
          onClick={() => navigate(selected.route)}
        >
          Enter
          <ArrowRight className="h-4 w-4" />
        </Button>
      </div>

      <CampusMetrics />
    </div>
  );
}

export default Dashboard;
