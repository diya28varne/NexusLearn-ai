export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  error?: string;
}

export interface UserProfile {
  id: string;
  display_name: string;
  email: string;
  role: "student" | "instructor" | "admin";
  enrolled_courses: string[];
}

export interface CourseSummary {
  code: string;
  title: string;
  description: string;
  scene_count: number;
}

export interface SceneEngagement {
  scene_id: string;
  display_name: string;
  current_occupancy: number;
  max_capacity: number;
  booking_status: string;
}

export interface CourseAnalytics {
  course_code: string;
  title: string;
  active_sessions: number;
  ai_queries_today: number;
  scenes: SceneEngagement[];
}

export interface AnalyticsOverview {
  students_online: number;
  students_online_delta: number;
  active_sessions: number;
  labs_running: number;
  ai_queries_today: number;
  ai_avg_latency_seconds: number;
}

export interface AIPerformancePoint {
  hour: string;
  query_count: number;
  avg_latency_ms: number;
}

export interface StudentProgress {
  course_code: string;
  weak_areas: {
    topic: string;
    mastery_level: number;
    error_count: number;
    recommended_revision: boolean;
  }[];
  recent_quizzes: {
    quiz_id: string;
    score_percent: number;
    taken_at: string;
  }[];
  recommendations: {
    topic: string;
    reason: string;
    priority: string;
  }[];
}

export interface SessionResponse {
  session_id: string;
  session_token: string;
  unity_scene_name: string;
  expires_at: string;
}
