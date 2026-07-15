"use client";

import { useState } from "react";
import { api } from "@/lib/api-client";
import type {
  CompanyReadiness,
  MockInterviewFeedback,
  MockInterviewStart,
  ReadinessDashboard,
  ResumeAnalysis,
} from "@/types/career";

const COMPANIES = ["google", "microsoft", "amazon", "meta", "adobe"] as const;

const SAMPLE_RESUME = `Alex Student
CS301 — Data Structures & Algorithms
Skills: Python, Java, BFS/DFS, binary trees, recursion
Projects: Campus pathfinder using graph algorithms; BST visualization tool
Education: B.Tech Computer Science, expected 2027
`;

function gaugeColor(percent: number): string {
  if (percent >= 75) return "text-emerald-400";
  if (percent >= 55) return "text-amber-400";
  return "text-rose-400";
}

function ReadinessGauge({ company }: { company: CompanyReadiness }) {
  const pct = company.readiness_percent;
  return (
    <div className="rounded-xl border border-white/10 bg-campus-card p-5">
      <div className="flex items-center justify-between">
        <h3 className="font-medium text-white">{company.display_name}</h3>
        <span className={`text-2xl font-semibold ${gaugeColor(pct)}`}>{pct}%</span>
      </div>
      <div className="mt-3 h-2 overflow-hidden rounded-full bg-white/10">
        <div
          className="h-full rounded-full bg-gradient-to-r from-campus-accent to-emerald-400"
          style={{ width: `${Math.min(100, pct)}%` }}
        />
      </div>
      {company.gaps.length > 0 && (
        <ul className="mt-3 space-y-1 text-xs text-slate-400">
          {company.gaps.slice(0, 2).map((gap) => (
            <li key={gap}>• {gap}</li>
          ))}
        </ul>
      )}
    </div>
  );
}

export function CareerClient({
  initialDashboard,
  courseCode,
}: {
  initialDashboard: ReadinessDashboard;
  courseCode: string;
}) {
  const [dashboard, setDashboard] = useState(initialDashboard);
  const [resumeText, setResumeText] = useState(SAMPLE_RESUME);
  const [targetCompany, setTargetCompany] = useState("google");
  const [resumeResult, setResumeResult] = useState<ResumeAnalysis | null>(null);
  const [interview, setInterview] = useState<MockInterviewStart | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [feedback, setFeedback] = useState<MockInterviewFeedback | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function refreshDashboard() {
    const data = await api.getCareerReadiness(courseCode);
    setDashboard(data);
  }

  async function handleAnalyzeResume() {
    setLoading(true);
    setError(null);
    try {
      const result = await api.analyzeResume({
        resume_text: resumeText,
        target_company: targetCompany,
        course_code: courseCode,
      });
      setResumeResult(result);
      await refreshDashboard();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Resume analysis failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleStartInterview(companyKey: string) {
    setLoading(true);
    setError(null);
    setFeedback(null);
    try {
      const start = await api.startMockInterview({
        company_key: companyKey,
        interview_type: "mixed",
        course_code: courseCode,
      });
      setInterview(start);
      setAnswers(
        Object.fromEntries(start.questions.map((q) => [q.question_id, ""])),
      );
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to start interview");
    } finally {
      setLoading(false);
    }
  }

  async function handleCompleteInterview() {
    if (!interview) return;
    setLoading(true);
    setError(null);
    try {
      const result = await api.completeMockInterview(interview.interview_id, {
        answers: interview.questions.map((q) => ({
          question_id: q.question_id,
          answer_text: answers[q.question_id] || "No answer provided.",
        })),
      });
      setFeedback(result);
      setInterview(null);
      await refreshDashboard();
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to submit interview");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-10">
      <section>
        <h3 className="text-lg font-medium text-white">Placement Readiness</h3>
        <p className="mt-1 text-sm text-slate-400">
          Goal: {dashboard.career_goal.replace(/_/g, " ")}
        </p>
        <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {dashboard.companies.map((c) => (
            <ReadinessGauge key={c.company_key} company={c} />
          ))}
        </div>
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-white/10 bg-campus-card p-5">
          <h3 className="font-medium text-white">Resume Analyzer</h3>
          <p className="mt-1 text-xs text-slate-400">ATS-style scoring and gap analysis</p>
          <select
            value={targetCompany}
            onChange={(e) => setTargetCompany(e.target.value)}
            className="mt-4 w-full rounded-lg border border-white/10 bg-black/30 px-3 py-2 text-sm text-white"
          >
            {COMPANIES.map((c) => (
              <option key={c} value={c}>
                {c.charAt(0).toUpperCase() + c.slice(1)}
              </option>
            ))}
          </select>
          <textarea
            value={resumeText}
            onChange={(e) => setResumeText(e.target.value)}
            rows={8}
            className="mt-3 w-full rounded-lg border border-white/10 bg-black/30 p-3 text-sm text-slate-200"
          />
          <button
            type="button"
            onClick={handleAnalyzeResume}
            disabled={loading}
            className="mt-3 rounded-lg bg-campus-accent px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
          >
            Analyze Resume
          </button>
          {resumeResult && (
            <div className="mt-4 space-y-2 text-sm">
              <p className="text-emerald-400">ATS Score: {Math.round(resumeResult.ats_score * 100)}%</p>
              <p className="text-slate-300">{resumeResult.summary}</p>
              <ul className="list-inside list-disc text-slate-400">
                {resumeResult.skill_gaps.slice(0, 3).map((g) => (
                  <li key={g}>{g}</li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="rounded-xl border border-white/10 bg-campus-card p-5">
          <h3 className="font-medium text-white">Mock Interview</h3>
          <p className="mt-1 text-xs text-slate-400">Text-based practice (voice in Phase H+)</p>

          {!interview && !feedback && (
            <div className="mt-4 flex flex-wrap gap-2">
              {COMPANIES.map((c) => (
                <button
                  key={c}
                  type="button"
                  onClick={() => handleStartInterview(c)}
                  disabled={loading}
                  className="rounded-lg border border-white/20 px-3 py-1.5 text-xs text-slate-200 hover:bg-white/5"
                >
                  {c.charAt(0).toUpperCase() + c.slice(1)}
                </button>
              ))}
            </div>
          )}

          {interview && (
            <div className="mt-4 space-y-4">
              <p className="text-xs uppercase tracking-wide text-campus-accent">
                {interview.company_key} — {interview.interview_type}
              </p>
              {interview.questions.map((q, i) => (
                <div key={q.question_id}>
                  <p className="text-sm text-white">
                    Q{i + 1}. {q.prompt}
                  </p>
                  <textarea
                    value={answers[q.question_id] ?? ""}
                    onChange={(e) =>
                      setAnswers((prev) => ({ ...prev, [q.question_id]: e.target.value }))
                    }
                    rows={3}
                    className="mt-2 w-full rounded-lg border border-white/10 bg-black/30 p-2 text-sm text-slate-200"
                    placeholder="Your answer…"
                  />
                </div>
              ))}
              <button
                type="button"
                onClick={handleCompleteInterview}
                disabled={loading}
                className="rounded-lg bg-emerald-600 px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
              >
                Submit & Get Feedback
              </button>
            </div>
          )}

          {feedback && (
            <div className="mt-4 space-y-2 text-sm">
              <p className="text-lg font-medium text-white">
                Overall: {Math.round(feedback.overall_score * 100)}%
              </p>
              <p className="text-slate-300">{feedback.summary}</p>
              <p className="text-emerald-400">
                Strengths: {feedback.strengths.join("; ") || "—"}
              </p>
              <p className="text-amber-400">
                Improve: {feedback.improvements.join("; ") || "—"}
              </p>
              <button
                type="button"
                onClick={() => setFeedback(null)}
                className="mt-2 text-xs text-campus-accent underline"
              >
                Start another mock
              </button>
            </div>
          )}
        </div>
      </section>

      {error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          {error}
        </div>
      )}
    </div>
  );
}
