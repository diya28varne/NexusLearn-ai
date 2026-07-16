import type { DailyActivity } from "@/types";
import { cn } from "@/lib/utils";

interface ActivityHeatmapProps {
  data: DailyActivity[];
}

function intensityColor(minutes: number): string {
  if (minutes === 0) return "#0d0d1f";
  if (minutes < 30) return "#2a2850";
  if (minutes < 60) return "#534AB7";
  if (minutes < 90) return "#9990e8";
  return "#534AB7";
}

export function ActivityHeatmap({ data }: ActivityHeatmapProps) {
  const weeks: DailyActivity[][] = [];
  for (let i = 0; i < data.length; i += 7) {
    weeks.push(data.slice(i, i + 7));
  }

  return (
    <div className="space-y-2">
      <div className="flex gap-1 overflow-x-auto">
        {weeks.map((week, wi) => (
          <div key={wi} className="flex flex-col gap-1">
            {week.map((day) => (
              <div
                key={day.date}
                title={`${day.date}: ${day.minutesStudied} min`}
                className={cn("h-4 w-4 rounded-sm transition-colors")}
                style={{ backgroundColor: intensityColor(day.minutesStudied) }}
              />
            ))}
          </div>
        ))}
      </div>
      <div className="flex items-center gap-2 text-xs text-text-muted">
        <span>Less</span>
        {[0, 30, 60, 90, 120].map((m) => (
          <div key={m} className="h-3 w-3 rounded-sm" style={{ backgroundColor: intensityColor(m) }} />
        ))}
        <span>More</span>
      </div>
    </div>
  );
}

export default ActivityHeatmap;
