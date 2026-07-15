"use client";

import { useEffect, useState } from "react";
import { CourseTabs } from "@/components/CourseTabs";
import { MetricsPanel } from "@/components/MetricsPanel";
import { SceneCard } from "@/components/SceneCard";
import { api } from "@/lib/api-client";
import type { AnalyticsOverview, CourseAnalytics } from "@/types/api";

const DEFAULT_COURSES = ["CS301", "PH201", "NT401"];

export function DashboardClient({
  initialOverview,
  initialOnline,
  initialCourse,
  courses,
}: {
  initialOverview: AnalyticsOverview;
  initialOnline: number;
  initialCourse: CourseAnalytics;
  courses: string[];
}) {
  const [selected, setSelected] = useState(initialCourse.course_code);
  const [overview, setOverview] = useState(initialOverview);
  const [online, setOnline] = useState(initialOnline);
  const [courseData, setCourseData] = useState(initialCourse);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const [ov, oc] = await Promise.all([
          api.getOverview(),
          api.getOnlineCount(),
        ]);
        setOverview(ov);
        setOnline(oc.count);
      } catch {
        /* keep last values */
      }
    }, 30000);
    return () => clearInterval(interval);
  }, []);

  async function handleCourseChange(code: string) {
    setSelected(code);
    setLoading(true);
    try {
      const data = await api.getCourseAnalytics(code);
      setCourseData(data);
    } catch {
      /* keep previous */
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8">
      <MetricsPanel overview={overview} onlineCount={online} />

      <section>
        <div className="mb-4 flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold text-white">Course Environments</h2>
            <p className="text-sm text-slate-400">
              Select a course and enter a virtual scene in Unity
            </p>
          </div>
          <CourseTabs
            courses={courses.length ? courses : DEFAULT_COURSES}
            selected={selected}
            onSelect={handleCourseChange}
          />
        </div>

        {loading ? (
          <p className="text-sm text-slate-400">Loading scenes…</p>
        ) : (
          <>
            <p className="mb-4 text-sm text-slate-300">
              <span className="font-medium text-white">{courseData.title}</span>
              {" · "}
              {courseData.active_sessions} active sessions ·{" "}
              {courseData.ai_queries_today} AI queries today
            </p>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
              {courseData.scenes.map((scene) => (
                <SceneCard
                  key={scene.scene_id}
                  courseCode={courseData.course_code}
                  scene={scene}
                />
              ))}
              {courseData.scenes.length === 0 && (
                <p className="text-sm text-slate-400">
                  No scenes configured for this course yet.
                </p>
              )}
            </div>
          </>
        )}
      </section>
    </div>
  );
}
