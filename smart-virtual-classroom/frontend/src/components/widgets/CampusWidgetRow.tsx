import { StreakWidget, DailyGoalWidget, AchievementBadges } from "@/components/widgets/GamificationWidgets";
import { QuickActionWidgets } from "@/components/widgets/QuickActionWidgets";

export function CampusWidgetRow({ showActions = true }: { showActions?: boolean }) {
  return (
    <div className="space-y-4">
      <div className="grid gap-4 lg:grid-cols-3">
        <StreakWidget />
        <DailyGoalWidget />
        <AchievementBadges />
      </div>
      {showActions && <QuickActionWidgets />}
    </div>
  );
}

export default CampusWidgetRow;
