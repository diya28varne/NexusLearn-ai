import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { CAMPUS_LOCATIONS } from "@/lib/constants";
import { CampusMetrics } from "@/components/dashboard/CampusMetrics";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export function Dashboard() {
  const navigate = useNavigate();
  const [selectedId, setSelectedId] = useState("tech_lab");
  const selected = CAMPUS_LOCATIONS.find((l) => l.id === selectedId) ?? CAMPUS_LOCATIONS[2];

  return (
    <div className="mx-auto max-w-6xl space-y-6 p-4 md:p-8">
      <div className="rounded-2xl border border-border bg-bg-surface/60 p-3 md:p-4">
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4 md:gap-4">
          {CAMPUS_LOCATIONS.map((location) => {
            const active = location.id === selectedId;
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
                <span className="text-4xl md:text-5xl">{location.icon}</span>
                <span className="mt-4 text-sm font-medium text-text-pri md:text-base">
                  {location.name}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-border bg-bg-surface px-5 py-4 md:px-6">
        <h2 className="text-lg font-semibold text-text-pri">{selected.name}</h2>
        <div className="flex flex-wrap items-center gap-4">
          <span className="text-sm text-text-sec">{selected.subtitle}</span>
          <Button
            variant="outline"
            className="border-purple/50 bg-transparent hover:bg-purple/10"
            onClick={() => navigate(selected.route)}
          >
            Enter
            <ArrowRight className="h-4 w-4" />
          </Button>
        </div>
      </div>

      <CampusMetrics />
    </div>
  );
}

export default Dashboard;
