export interface TwinDimensions {
  learning_speed: number;
  focus_level: number;
  memory_retention: number;
  confidence_level: number;
  attendance_rate: number;
  coding_ability: number;
  communication_skills: number;
  interview_readiness: number;
  career_goal: string;
  learning_style: string;
}

export interface TopicMastery {
  score: number;
  last_seen: string;
  error_count: number;
}

export interface DigitalTwin {
  user_id: string;
  course_code: string;
  version: number;
  updated_at: string;
  knowledge_score: number;
  dimensions: TwinDimensions;
  topic_mastery: Record<string, TopicMastery>;
  weak_topics: string[];
  strong_topics: string[];
  inferred_signals: {
    prefers_voice: boolean;
    avg_session_minutes: number;
    peak_focus_hour_utc: number;
  };
}

export interface TwinSnapshot {
  date: string;
  knowledge_score: number;
  dimensions: TwinDimensions;
}

export interface TwinHistory {
  course_code: string;
  snapshots: TwinSnapshot[];
}
