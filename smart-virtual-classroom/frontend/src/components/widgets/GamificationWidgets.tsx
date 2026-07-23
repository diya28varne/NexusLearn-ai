import {
  Bot,
  Building2,
  Flame,
  FlaskConical,
  Sword,
  Zap,
  type LucideIcon,
} from "lucide-react";
import { BADGES, DEMO_GAMIFICATION } from "@/data/gamification";
import { cn } from "@/lib/utils";

const BADGE_ICONS: Record<string, LucideIcon> = {
  Sword,
  Flame,
  Zap,
  Building2,
  FlaskConical,
  Bot,
};

const WEEK_DAYS = ["M", "T", "W", "T", "F", "S", "S"];

export function StreakWidget({ compact = false }: { compact?: boolean }) {
  const { streakDays, longestStreak, weeklyActivity } = DEMO_GAMIFICATION;

  return (
    <div
      className={cn(
        "rounded-2xl border border-amber/30 bg-gradient-to-br from-amber/10 to-bg-surface p-4",
        compact && "p-3",
      )}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-amber/20 glow-purple">
            <Flame className="h-6 w-6 text-amber tower-float" />
          </div>
          <div>
            <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted">
              Study Streak
            </p>
            <p className="text-2xl font-black text-text-pri">
              {streakDays}
              <span className="ml-1 text-sm font-semibold text-amber">days</span>
            </p>
          </div>
        </div>
        {!compact && (
          <div className="text-right">
            <p className="text-[10px] uppercase tracking-wider text-text-muted">Best</p>
            <p className="text-lg font-bold text-teal">{longestStreak}d</p>
          </div>
        )}
      </div>
      <div className="mt-3 flex justify-between gap-1">
        {weeklyActivity.map((active, i) => (
          <div key={i} className="flex flex-1 flex-col items-center gap-1">
            <div
              className={cn(
                "flex h-7 w-full max-w-[36px] items-center justify-center rounded-lg text-[10px] font-bold transition-all",
                active
                  ? "bg-amber/25 text-amber ring-1 ring-amber/50"
                  : "bg-bg-raised text-text-muted",
              )}
            >
              {active ? <Flame className="h-3.5 w-3.5" /> : "·"}
            </div>
            <span className="text-[9px] text-text-muted">{WEEK_DAYS[i]}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export function DailyGoalWidget() {
  const { dailyGoalMinutes, dailyMinutesDone } = DEMO_GAMIFICATION;
  const pct = Math.min(100, Math.round((dailyMinutesDone / dailyGoalMinutes) * 100));
  const circumference = 2 * Math.PI * 36;
  const offset = circumference - (pct / 100) * circumference;

  return (
    <div className="rounded-2xl border border-teal/30 bg-gradient-to-br from-teal/10 to-bg-surface p-4">
      <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted">
        Daily Goal
      </p>
      <div className="mt-2 flex items-center gap-4">
        <div className="relative h-20 w-20 shrink-0">
          <svg className="h-20 w-20 -rotate-90" viewBox="0 0 80 80">
            <circle cx="40" cy="40" r="36" fill="none" stroke="currentColor" strokeWidth="6" className="text-bg-raised" />
            <circle
              cx="40"
              cy="40"
              r="36"
              fill="none"
              stroke="currentColor"
              strokeWidth="6"
              strokeLinecap="round"
              className="text-teal transition-all duration-700"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
            />
          </svg>
          <span className="absolute inset-0 flex items-center justify-center text-sm font-black text-text-pri">
            {pct}%
          </span>
        </div>
        <div>
          <p className="text-xl font-bold text-text-pri">
            {dailyMinutesDone}
            <span className="text-sm font-normal text-text-sec"> / {dailyGoalMinutes} min</span>
          </p>
          <p className="mt-1 text-xs text-teal">
            {dailyGoalMinutes - dailyMinutesDone > 0
              ? `${dailyGoalMinutes - dailyMinutesDone} min to hit goal`
              : "Goal crushed! 🎯"}
          </p>
        </div>
      </div>
    </div>
  );
}

export function AchievementBadges() {
  return (
    <div className="rounded-2xl border border-border bg-bg-surface/80 p-4">
      <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted">
        Achievement Badges
      </p>
      <div className="mt-3 flex flex-wrap gap-2">
        {BADGES.map((badge) => {
          const Icon = BADGE_ICONS[badge.icon] ?? Zap;
          return (
            <div
              key={badge.id}
              title={`${badge.name}: ${badge.description}`}
              className={cn(
                "group relative flex h-11 w-11 items-center justify-center rounded-xl border transition-all",
                badge.unlocked
                  ? "border-purple/40 bg-purple/10 hover:scale-110"
                  : "border-border bg-bg-raised opacity-40 grayscale",
              )}
              style={
                badge.unlocked
                  ? { boxShadow: `0 0 12px ${badge.color}33` }
                  : undefined
              }
            >
              <Icon
                className="h-5 w-5"
                style={{ color: badge.unlocked ? badge.color : undefined }}
              />
            </div>
          );
        })}
      </div>
      <p className="mt-2 text-[11px] text-text-muted">
        {BADGES.filter((b) => b.unlocked).length}/{BADGES.length} unlocked
      </p>
    </div>
  );
}

export default StreakWidget;
