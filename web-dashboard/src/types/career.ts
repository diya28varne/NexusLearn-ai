export type ReadinessBreakdown = {
  dsa: number;
  projects: number;
  resume: number;
  communication: number;
  core: number;
  mock_interview: number;
};

export type CompanyReadiness = {
  company_key: string;
  display_name: string;
  readiness_percent: number;
  breakdown: ReadinessBreakdown;
  gaps: string[];
  recommendations: string[];
};

export type ReadinessDashboard = {
  course_code: string;
  career_goal: string;
  companies: CompanyReadiness[];
};

export type ResumeAnalysis = {
  ats_score: number;
  summary: string;
  skill_gaps: string[];
  project_suggestions: string[];
  improvements: string[];
};

export type MockQuestion = {
  question_id: string;
  prompt: string;
  category: string;
};

export type MockInterviewStart = {
  interview_id: string;
  company_key: string;
  interview_type: string;
  status: string;
  questions: MockQuestion[];
};

export type MockInterviewFeedback = {
  interview_id: string;
  company_key: string;
  overall_score: number;
  communication_score: number;
  technical_score: number;
  summary: string;
  strengths: string[];
  improvements: string[];
  question_feedback: { question_id: string; feedback: string }[];
};
