"use client";

import dynamic from "next/dynamic";
import { useState } from "react";
import { api } from "@/lib/api-client";
import type { CodeLanguage, CodeReviewResult, CodeRunResult } from "@/types/code";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), { ssr: false });

const DEFAULT_PYTHON = `def two_sum(nums, target):
    seen = {}
    for i, n in enumerate(nums):
        if target - n in seen:
            return [seen[target - n], i]
        seen[n] = i
    return []

print(two_sum([2, 7, 11, 15], 9))
`;

export function PlaygroundClient({ courseCode }: { courseCode: string }) {
  const [language, setLanguage] = useState<CodeLanguage>("python");
  const [source, setSource] = useState(DEFAULT_PYTHON);
  const [stdin, setStdin] = useState("");
  const [problem, setProblem] = useState("Two Sum — return indices of two numbers that add to target");
  const [output, setOutput] = useState<CodeRunResult | null>(null);
  const [review, setReview] = useState<CodeReviewResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleRun() {
    setLoading(true);
    setError(null);
    setReview(null);
    try {
      const result = await api.runCode({
        language,
        source_code: source,
        stdin,
        course_code: courseCode,
      });
      setOutput(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Run failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleReview() {
    setLoading(true);
    setError(null);
    try {
      const result = await api.reviewCode({
        language,
        source_code: source,
        course_code: courseCode,
        problem_description: problem,
      });
      setReview(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Review failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center gap-4">
        <select
          value={language}
          onChange={(e) => setLanguage(e.target.value as CodeLanguage)}
          className="rounded-lg border border-white/10 bg-campus-bg px-3 py-2 text-sm text-white"
        >
          <option value="python">Python</option>
          <option value="javascript">JavaScript</option>
        </select>
        <button
          type="button"
          onClick={handleRun}
          disabled={loading}
          className="rounded-lg bg-campus-accent px-4 py-2 text-sm font-medium text-white disabled:opacity-50"
        >
          Run
        </button>
        <button
          type="button"
          onClick={handleReview}
          disabled={loading}
          className="rounded-lg border border-campus-accent/50 px-4 py-2 text-sm text-campus-accent disabled:opacity-50"
        >
          AI Review
        </button>
      </div>

      <div className="overflow-hidden rounded-xl border border-white/10">
        <MonacoEditor
          height="360px"
          language={language}
          theme="vs-dark"
          value={source}
          onChange={(v) => setSource(v ?? "")}
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            scrollBeyondLastLine: false,
          }}
        />
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <div>
          <label className="text-xs text-slate-400">Stdin (optional)</label>
          <textarea
            value={stdin}
            onChange={(e) => setStdin(e.target.value)}
            rows={3}
            className="mt-1 w-full rounded-lg border border-white/10 bg-campus-bg px-3 py-2 text-sm text-white"
          />
        </div>
        <div>
          <label className="text-xs text-slate-400">Problem description (for AI review)</label>
          <textarea
            value={problem}
            onChange={(e) => setProblem(e.target.value)}
            rows={3}
            className="mt-1 w-full rounded-lg border border-white/10 bg-campus-bg px-3 py-2 text-sm text-white"
          />
        </div>
      </div>

      {error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          {error}
        </div>
      )}

      {output && (
        <section className="rounded-xl border border-white/10 bg-campus-card p-6">
          <div className="flex items-center justify-between">
            <h3 className="font-medium text-white">Output</h3>
            <span className="text-xs text-slate-400">
              exit {output.exit_code} · {output.execution_ms}ms
            </span>
          </div>
          {output.stdout && (
            <pre className="mt-3 overflow-x-auto rounded-lg bg-campus-bg p-4 text-sm text-campus-success">
              {output.stdout}
            </pre>
          )}
          {output.stderr && (
            <pre className="mt-3 overflow-x-auto rounded-lg bg-campus-bg p-4 text-sm text-campus-warn">
              {output.stderr}
            </pre>
          )}
        </section>
      )}

      {review && (
        <section className="rounded-xl border border-campus-accent/30 bg-campus-card p-6">
          <div className="flex items-center justify-between">
            <h3 className="font-medium text-white">AI Code Review</h3>
            <span className="text-sm text-campus-accent">
              Score: {Math.round(review.score * 100)}%
            </span>
          </div>
          <p className="mt-3 text-sm text-slate-300">{review.summary}</p>
          <p className="mt-2 text-xs text-slate-400">Complexity: {review.complexity}</p>
          {review.strengths.length > 0 && (
            <ul className="mt-3 list-disc pl-5 text-sm text-campus-success">
              {review.strengths.map((s) => (
                <li key={s}>{s}</li>
              ))}
            </ul>
          )}
          {review.issues.length > 0 && (
            <ul className="mt-3 space-y-2">
              {review.issues.map((issue, i) => (
                <li key={i} className="rounded bg-campus-bg/60 px-3 py-2 text-sm text-slate-300">
                  <span className="uppercase text-xs text-campus-warn">{issue.severity}</span>
                  {" — "}
                  {issue.message}
                </li>
              ))}
            </ul>
          )}
          {review.hints.length > 0 && (
            <div className="mt-4">
              <p className="text-xs text-slate-400">Hints</p>
              <ul className="mt-1 list-disc pl-5 text-sm text-slate-300">
                {review.hints.map((h) => (
                  <li key={h}>{h}</li>
                ))}
              </ul>
            </div>
          )}
        </section>
      )}
    </div>
  );
}
