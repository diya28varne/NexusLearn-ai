export interface Badge {
  id: string;
  name: string;
  icon: string;
  description: string;
  unlocked: boolean;
  color: string;
}

export interface GamificationStats {
  streakDays: number;
  longestStreak: number;
  dailyGoalMinutes: number;
  dailyMinutesDone: number;
  weeklyActivity: boolean[];
  totalXp: number;
  level: number;
  questsClearedToday: number;
  focusScore: number;
}

export const DEMO_GAMIFICATION: GamificationStats = {
  streakDays: 12,
  longestStreak: 18,
  dailyGoalMinutes: 90,
  dailyMinutesDone: 62,
  weeklyActivity: [true, true, true, true, true, true, false],
  totalXp: 4850,
  level: 8,
  questsClearedToday: 3,
  focusScore: 87,
};

export const BADGES: Badge[] = [
  {
    id: "first_quest",
    name: "First Blood",
    icon: "Sword",
    description: "Complete your first quest",
    unlocked: true,
    color: "#534AB7",
  },
  {
    id: "streak_7",
    name: "Week Warrior",
    icon: "Flame",
    description: "7-day study streak",
    unlocked: true,
    color: "#EF9F27",
  },
  {
    id: "streak_14",
    name: "Fortnight Focus",
    icon: "Zap",
    description: "14-day streak",
    unlocked: false,
    color: "#1D9E75",
  },
  {
    id: "tower_floor2",
    name: "Core Climber",
    icon: "Building2",
    description: "Reach Engineering Core floor",
    unlocked: true,
    color: "#06b6d4",
  },
  {
    id: "lab_master",
    name: "Lab Rat",
    icon: "FlaskConical",
    description: "Finish 5 lab sessions",
    unlocked: true,
    color: "#ec4899",
  },
  {
    id: "ai_scholar",
    name: "AI Scholar",
    icon: "Bot",
    description: "50 AI tutor questions",
    unlocked: false,
    color: "#9990e8",
  },
];
