import { Header } from "@/components/Header";
import { LibraryClient } from "@/components/library/LibraryClient";
import { api } from "@/lib/api-client";
import type { KnowledgeGraph, LibraryDocument } from "@/types/library";

export default async function LibraryPage() {
  let documents: LibraryDocument[] = [];
  let graph: KnowledgeGraph = { course_code: "CS301", nodes: [], edges: [] };
  let error: string | null = null;

  try {
    [documents, graph] = await Promise.all([
      api.listLibraryDocuments("CS301"),
      api.getKnowledgeGraph("CS301"),
    ]);
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load library";
  }

  return (
    <>
      <Header />
      <main className="mx-auto max-w-7xl px-6 py-8">
        <h2 className="text-2xl font-semibold text-white">AI Library</h2>
        <p className="mt-1 text-sm text-slate-400">
          Upload course materials — search, summarize, flashcards, and knowledge graph
        </p>

        {error && (
          <div className="mt-6 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
            {error}
          </div>
        )}

        <div className="mt-8">
          <LibraryClient
            initialDocuments={documents}
            initialGraph={graph}
            courseCode="CS301"
          />
        </div>
      </main>
    </>
  );
}
