"use client";

import { useState } from "react";
import { api } from "@/lib/api-client";
import type {
  Flashcard,
  KnowledgeGraph,
  LibraryDocument,
  LibrarySearchHit,
  LibrarySummary,
} from "@/types/library";
import { KnowledgeGraphView } from "@/components/library/KnowledgeGraphView";

export function LibraryClient({
  initialDocuments,
  initialGraph,
  courseCode,
}: {
  initialDocuments: LibraryDocument[];
  initialGraph: KnowledgeGraph;
  courseCode: string;
}) {
  const [documents, setDocuments] = useState(initialDocuments);
  const [graph] = useState(initialGraph);
  const [query, setQuery] = useState("");
  const [hits, setHits] = useState<LibrarySearchHit[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [summary, setSummary] = useState<LibrarySummary | null>(null);
  const [flashcards, setFlashcards] = useState<Flashcard[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleUpload(file: File) {
    setLoading(true);
    setError(null);
    try {
      const doc = await api.uploadLibraryDocument(courseCode, file);
      setDocuments((prev) => [doc, ...prev]);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleSearch() {
    if (!query.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const result = await api.searchLibrary(courseCode, query);
      setHits(result.hits);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Search failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleSummarize(id: string) {
    setSelectedId(id);
    setLoading(true);
    setError(null);
    try {
      const result = await api.summarizeDocument(id);
      setSummary(result);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Summarize failed");
    } finally {
      setLoading(false);
    }
  }

  async function handleFlashcards(id: string) {
    setSelectedId(id);
    setLoading(true);
    setError(null);
    try {
      const result = await api.generateFlashcards(id);
      setFlashcards(result.flashcards);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Flashcard generation failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8">
      <section className="rounded-xl border border-white/10 bg-campus-card p-6">
        <h2 className="text-lg font-semibold text-white">Upload Material</h2>
        <p className="mt-1 text-sm text-slate-400">PDF or text files — chunked and indexed for RAG</p>
        <input
          type="file"
          accept=".txt,.pdf,text/plain,application/pdf"
          className="mt-4 block w-full text-sm text-slate-300 file:mr-4 file:rounded-lg file:border-0 file:bg-campus-accent file:px-4 file:py-2 file:text-sm file:font-medium file:text-white hover:file:bg-campus-accent/90"
          onChange={(e) => {
            const file = e.target.files?.[0];
            if (file) void handleUpload(file);
          }}
          disabled={loading}
        />
      </section>

      {error && (
        <div className="rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
          {error}
        </div>
      )}

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-white/10 bg-campus-card p-6">
          <h2 className="text-lg font-semibold text-white">Documents</h2>
          <ul className="mt-4 space-y-3">
            {documents.length === 0 && (
              <li className="text-sm text-slate-500">No documents yet — upload a file above.</li>
            )}
            {documents.map((doc) => (
              <li key={doc.id} className="rounded-lg bg-campus-bg/60 px-4 py-3">
                <p className="font-medium text-white">{doc.title}</p>
                <p className="text-xs text-slate-400">
                  {doc.chunk_count} chunks · {doc.status}
                </p>
                <div className="mt-2 flex gap-2">
                  <button
                    type="button"
                    onClick={() => handleSummarize(doc.id)}
                    className="rounded bg-white/10 px-2 py-1 text-xs text-slate-200 hover:bg-white/20"
                  >
                    Summarize
                  </button>
                  <button
                    type="button"
                    onClick={() => handleFlashcards(doc.id)}
                    className="rounded bg-white/10 px-2 py-1 text-xs text-slate-200 hover:bg-white/20"
                  >
                    Flashcards
                  </button>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-xl border border-white/10 bg-campus-card p-6">
          <h2 className="text-lg font-semibold text-white">Semantic Search</h2>
          <div className="mt-4 flex gap-2">
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search your library…"
              className="flex-1 rounded-lg border border-white/10 bg-campus-bg px-3 py-2 text-sm text-white placeholder:text-slate-500"
            />
            <button
              type="button"
              onClick={handleSearch}
              disabled={loading}
              className="rounded-lg bg-campus-accent px-4 py-2 text-sm font-medium text-white"
            >
              Search
            </button>
          </div>
          <ul className="mt-4 space-y-3">
            {hits.map((hit, i) => (
              <li key={i} className="rounded-lg bg-campus-bg/60 px-4 py-3 text-sm text-slate-300">
                <p className="text-xs text-campus-accent">{hit.document_title}</p>
                <p className="mt-1">{hit.chunk_text.slice(0, 200)}…</p>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {summary && selectedId === summary.document_id && (
        <section className="rounded-xl border border-white/10 bg-campus-card p-6">
          <h2 className="text-lg font-semibold text-white">Summary — {summary.title}</h2>
          <p className="mt-3 text-sm text-slate-300">{summary.summary}</p>
          <ul className="mt-4 list-disc space-y-1 pl-5 text-sm text-slate-400">
            {summary.key_points.map((point) => (
              <li key={point}>{point}</li>
            ))}
          </ul>
        </section>
      )}

      {flashcards.length > 0 && (
        <section className="rounded-xl border border-white/10 bg-campus-card p-6">
          <h2 className="text-lg font-semibold text-white">Flashcards</h2>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            {flashcards.map((card, i) => (
              <div key={i} className="rounded-lg bg-campus-bg/60 px-4 py-3">
                <p className="text-sm font-medium text-white">{card.front}</p>
                <p className="mt-2 text-sm text-slate-400">{card.back}</p>
              </div>
            ))}
          </div>
        </section>
      )}

      <section>
        <h2 className="mb-4 text-lg font-semibold text-white">Knowledge Graph — {courseCode}</h2>
        <KnowledgeGraphView graph={graph} />
      </section>
    </div>
  );
}
