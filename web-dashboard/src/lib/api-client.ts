import type {
  AnalyticsOverview,
  ApiEnvelope,
  AIPerformancePoint,
  CourseAnalytics,
  CourseSummary,
  SessionResponse,
  StudentProgress,
  UserProfile,
} from "@/types/api";
import type { DigitalTwin, TwinHistory } from "@/types/twin";
import type { AdaptiveNextResponse } from "@/types/adaptive";
import type {
  CodeLanguage,
  CodeReviewResult,
  CodeRunResult,
  CodeSubmission,
} from "@/types/code";
import type {
  Flashcard,
  KnowledgeGraph,
  LibraryDocument,
  LibrarySearchHit,
  LibrarySummary,
} from "@/types/library";
import type {
  MockInterviewFeedback,
  MockInterviewStart,
  ReadinessDashboard,
  ResumeAnalysis,
} from "@/types/career";
import type { MainTowerRoadmaps } from "@/types/campus";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";
const AUTH_TOKEN = process.env.NEXT_PUBLIC_AUTH_TOKEN ?? "dev-token";

async function apiGet<T>(path: string): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      Authorization: `Bearer ${AUTH_TOKEN}`,
      Accept: "application/json",
    },
    cache: "no-store",
  });

  if (!res.ok) {
    throw new Error(`API ${path} failed: ${res.status}`);
  }

  const body = (await res.json()) as ApiEnvelope<T>;
  if (!body.success) {
    throw new Error(body.error ?? "Unknown API error");
  }
  return body.data;
}

async function apiPost<TReq, TRes>(path: string, payload: TReq): Promise<TRes> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${AUTH_TOKEN}`,
      Accept: "application/json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    throw new Error(`API POST ${path} failed: ${res.status}`);
  }

  const body = (await res.json()) as ApiEnvelope<TRes>;
  if (!body.success) {
    throw new Error(body.error ?? "Unknown API error");
  }
  return body.data;
}

async function apiPostEmpty<TRes>(path: string): Promise<TRes> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: {
      Authorization: `Bearer ${AUTH_TOKEN}`,
      Accept: "application/json",
    },
  });

  if (!res.ok) {
    throw new Error(`API POST ${path} failed: ${res.status}`);
  }

  const body = (await res.json()) as ApiEnvelope<TRes>;
  if (!body.success) {
    throw new Error(body.error ?? "Unknown API error");
  }
  return body.data;
}

async function apiUploadLibrary(courseCode: string, file: File): Promise<LibraryDocument> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(
    `${API_BASE}/library/upload?course_code=${encodeURIComponent(courseCode)}`,
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${AUTH_TOKEN}`,
        Accept: "application/json",
      },
      body: form,
    },
  );

  if (!res.ok) {
    throw new Error(`Library upload failed: ${res.status}`);
  }

  const body = (await res.json()) as ApiEnvelope<LibraryDocument>;
  if (!body.success) {
    throw new Error(body.error ?? "Upload failed");
  }
  return body.data;
}

export const api = {
  getMe: () => apiGet<UserProfile>("/users/me"),
  listCourses: () => apiGet<CourseSummary[]>("/courses"),
  getOverview: () => apiGet<AnalyticsOverview>("/analytics/overview"),
  getCourseAnalytics: (code: string) =>
    apiGet<CourseAnalytics>(`/analytics/courses/${code}`),
  getAIPerformance: (hours = 24) =>
    apiGet<{ points: AIPerformancePoint[] }>(
      `/analytics/ai/performance?hours=${hours}`,
    ),
  getProgress: (courseCode: string) =>
    apiGet<StudentProgress>(
      `/analytics/progress/me?course_code=${encodeURIComponent(courseCode)}`,
    ),
  getTwin: (courseCode: string) =>
    apiGet<DigitalTwin>(`/twin/me?course_code=${encodeURIComponent(courseCode)}`),
  getTwinHistory: (courseCode: string, days = 30) =>
    apiGet<TwinHistory>(
      `/twin/me/history?course_code=${encodeURIComponent(courseCode)}&days=${days}`,
    ),
  getAdaptiveNext: (courseCode: string, minutes = 60) =>
    apiGet<AdaptiveNextResponse>(
      `/adaptive/next?course_code=${encodeURIComponent(courseCode)}&minutes_available=${minutes}`,
    ),
  getMainTowerRoadmaps: (courseCode: string, subject?: string) =>
    apiGet<MainTowerRoadmaps>(
      `/campus/roadmaps?course_code=${encodeURIComponent(courseCode)}${
        subject ? `&subject=${encodeURIComponent(subject)}` : ""
      }`,
    ),
  listLibraryDocuments: (courseCode: string) =>
    apiGet<LibraryDocument[]>(
      `/library/documents?course_code=${encodeURIComponent(courseCode)}`,
    ),
  uploadLibraryDocument: (courseCode: string, file: File) =>
    apiUploadLibrary(courseCode, file),
  searchLibrary: (courseCode: string, query: string) =>
    apiGet<{ query: string; hits: LibrarySearchHit[] }>(
      `/library/search?course_code=${encodeURIComponent(courseCode)}&q=${encodeURIComponent(query)}`,
    ),
  summarizeDocument: (documentId: string) =>
    apiPostEmpty<LibrarySummary>(`/library/${documentId}/summarize`),
  generateFlashcards: (documentId: string) =>
    apiPostEmpty<{ document_id: string; title: string; flashcards: Flashcard[] }>(
      `/library/${documentId}/flashcards`,
    ),
  getKnowledgeGraph: (courseCode: string) =>
    apiGet<KnowledgeGraph>(
      `/library/knowledge-graph?course_code=${encodeURIComponent(courseCode)}`,
    ),
  runCode: (payload: {
    language: CodeLanguage;
    source_code: string;
    stdin?: string;
    course_code: string;
  }) => apiPost<typeof payload, CodeRunResult>("/code/run", payload),
  reviewCode: (payload: {
    language: CodeLanguage;
    source_code: string;
    course_code: string;
    problem_description?: string;
  }) => apiPost<typeof payload, CodeReviewResult>("/code/review", payload),
  listCodeSubmissions: () => apiGet<CodeSubmission[]>("/code/submissions/me"),
  analyzeResume: (payload: {
    resume_text: string;
    target_company: string;
    course_code: string;
  }) => apiPost<typeof payload, ResumeAnalysis>("/career/resume/analyze", payload),
  getCareerReadiness: (courseCode: string, company?: string) =>
    apiGet<ReadinessDashboard>(
      `/career/readiness?course_code=${encodeURIComponent(courseCode)}${
        company ? `&company=${encodeURIComponent(company)}` : ""
      }`,
    ),
  startMockInterview: (payload: {
    company_key: string;
    interview_type: string;
    course_code: string;
  }) => apiPost<typeof payload, MockInterviewStart>("/interviews/mock/start", payload),
  completeMockInterview: (
    interviewId: string,
    payload: { answers: { question_id: string; answer_text: string }[] },
  ) =>
    apiPost<typeof payload, MockInterviewFeedback>(
      `/interviews/mock/${interviewId}/complete`,
      payload,
    ),
  getMockInterviewFeedback: (interviewId: string) =>
    apiGet<MockInterviewFeedback>(`/interviews/mock/${interviewId}/feedback`),
  getOnlineCount: () =>
    apiGet<{ count: number; cached_at: string }>("/presence/online-count"),
  createSession: (courseCode: string, sceneId: string) =>
    apiPost<{ course_code: string; scene_id: string; platform: string }, SessionResponse>(
      "/sessions",
      { course_code: courseCode, scene_id: sceneId, platform: "desktop" },
    ),
};
