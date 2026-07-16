export interface Student {
  id: string;
  firebaseUid: string;
  name: string;
  email: string;
  avatarUrl?: string;
  enrolledSubjects: { subjectId: string; enrolledAt: string }[];
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
}

export interface QuizQuestion {
  question: string;
  options: string[];
  correct: number;
  explanation: string;
}

export interface QuizResult {
  id: string;
  subject: string;
  topic: string;
  score: number;
  totalQuestions: number;
  timeTaken: number;
  takenAt: string;
  trend: "up" | "down" | "same";
}

export interface SkillScores {
  dsa: number;
  algorithms: number;
  oop: number;
  networks: number;
  os: number;
  dbms: number;
}

export interface DailyActivity {
  date: string;
  minutesStudied: number;
  questionsAsked: number;
}

export interface Recommendation {
  topic: string;
  mastery: number;
  subject: string;
}

export interface AnalyticsData {
  skillScores: SkillScores;
  classAverage: SkillScores;
  weeklyActivity: DailyActivity[];
  quizHistory: QuizResult[];
  recommendations: Recommendation[];
  aiTimeline: { date: string; count: number; label?: string }[];
  topicDifficulty: { topic: string; percent: number }[];
  focusScore: number;
}

export interface LabSession {
  labType: string;
  startTime: string;
  endTime?: string;
  completionPercent: number;
}

export interface WhiteboardStroke {
  id: string;
  points: { x: number; y: number }[];
  color: string;
  width: number;
  userId: string;
}

export interface ClassroomQuestion {
  id: string;
  author: string;
  text: string;
  pinned: boolean;
  timestamp: string;
}

export interface Participant {
  id: string;
  name: string;
  status: "active" | "idle";
  handRaised: boolean;
}

export type BuildingId = "main_tower" | "lecture_hall" | "tech_lab" | "library";

export interface BuildingConfig {
  id: BuildingId;
  name: string;
  color: string;
  route: string;
  position: [number, number, number];
}
