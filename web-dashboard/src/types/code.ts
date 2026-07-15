export type CodeLanguage = "python" | "javascript";

export interface CodeRunResult {
  stdout: string;
  stderr: string;
  exit_code: number;
  execution_ms: number;
  language: CodeLanguage;
}

export interface CodeIssue {
  severity: "error" | "warning" | "info";
  message: string;
  line?: number | null;
}

export interface CodeReviewResult {
  score: number;
  summary: string;
  issues: CodeIssue[];
  hints: string[];
  complexity: string;
  strengths: string[];
}

export interface CodeSubmission {
  id: string;
  language: CodeLanguage;
  course_code: string;
  exit_code: number | null;
  review_score: number | null;
  created_at: string;
}
