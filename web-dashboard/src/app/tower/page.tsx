import Link from "next/link";
import { SubjectRoadmapHub } from "@/components/tower/SubjectRoadmapHub";
import { api } from "@/lib/api-client";
import type { MainTowerRoadmaps } from "@/types/campus";

export default async function TowerPage({
  searchParams,
}: {
  searchParams: { course?: string };
}) {
  const courseCode = searchParams.course ?? "CS301";
  let roadmaps: MainTowerRoadmaps = {
    course_code: courseCode,
    hub_scene: "main_tower",
    subjects: [],
  };
  let error: string | null = null;

  try {
    roadmaps = await api.getMainTowerRoadmaps(courseCode);
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load roadmaps";
  }

  return (
    <div className="tower-grid-bg min-h-screen">
      {/* Compact game header */}
      <header className="sticky top-0 z-20 border-b border-cyan-500/20 bg-black/60 backdrop-blur-md">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-3">
          <div>
            <p className="text-[10px] font-bold uppercase tracking-[0.35em] text-cyan-400">
              NexusLearn AI
            </p>
            <h1 className="text-lg font-black uppercase tracking-wide text-white">
              🏛 Main Tower
            </h1>
          </div>
          <nav className="flex items-center gap-4 text-xs font-semibold uppercase tracking-wide">
            <Link href="/playground" className="text-cyan-300 hover:text-white">
              Training
            </Link>
            <Link href="/career" className="text-pink-300 hover:text-white">
              Career
            </Link>
            <Link href="/" className="text-slate-400 hover:text-white">
              Exit
            </Link>
          </nav>
        </div>
      </header>

      <main className="relative mx-auto max-w-7xl px-6 py-8">
        {/* Decorative tower silhouette */}
        <div className="pointer-events-none absolute right-0 top-0 hidden h-64 w-64 opacity-10 lg:block">
          <div className="mx-auto h-full w-32 rounded-t-full bg-gradient-to-b from-indigo-400 to-transparent" />
        </div>

        <div className="relative">
          <p className="text-xs font-bold uppercase tracking-[0.4em] text-indigo-400">
            ◆ Skill Tree Hub ◆
          </p>
          <h2 className="mt-2 bg-gradient-to-r from-white via-cyan-100 to-indigo-200 bg-clip-text text-4xl font-black uppercase tracking-tight text-transparent">
            Placement Quest Map
          </h2>
          <p className="mt-2 max-w-2xl text-sm text-slate-400">
            Pick your class — DSA, OS, CN, DBMS, SQL, or Aptitude — and clear quests to level up
            for interviews.
          </p>
        </div>

        {error && (
          <div className="mt-6 rounded-xl border border-red-500/40 bg-red-950/40 p-4 text-sm text-red-300">
            ⚠ {error}
          </div>
        )}

        <div className="mt-8">
          <SubjectRoadmapHub initialData={roadmaps} courseCode={courseCode} />
        </div>
      </main>
    </div>
  );
}
