import { Header } from "@/components/Header";
import { CareerClient } from "@/components/career/CareerClient";
import { api } from "@/lib/api-client";
import type { ReadinessDashboard } from "@/types/career";

export default async function CareerPage() {
  let dashboard: ReadinessDashboard = {
    course_code: "CS301",
    career_goal: "google_swe_intern",
    companies: [],
  };
  let error: string | null = null;

  try {
    dashboard = await api.getCareerReadiness("CS301");
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load career dashboard";
  }

  return (
    <>
      <Header />
      <main className="mx-auto max-w-7xl px-6 py-8">
        <h2 className="text-2xl font-semibold text-white">Career & Placement</h2>
        <p className="mt-1 text-sm text-slate-400">
          Resume analysis, company readiness scores, and mock interviews
        </p>

        {error && (
          <div className="mt-6 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-300">
            {error}
          </div>
        )}

        <div className="mt-8">
          <CareerClient initialDashboard={dashboard} courseCode="CS301" />
        </div>
      </main>
    </>
  );
}
