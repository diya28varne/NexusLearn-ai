import { Header } from "@/components/Header";
import { AdaptiveNextWidget } from "@/components/AdaptiveNextWidget";
import { DashboardClient } from "@/components/DashboardClient";import { api } from "@/lib/api-client";

export default async function HomePage() {
  let userName = "Guest";
  let courses: string[] = [];
  let overview = {
    students_online: 0,
    students_online_delta: 0,
    active_sessions: 0,
    labs_running: 0,
    ai_queries_today: 0,
    ai_avg_latency_seconds: 0,
  };
  let online = 0;
  let courseAnalytics = {
    course_code: "CS301",
    title: "Data Structures & Algorithms",
    active_sessions: 0,
    ai_queries_today: 0,
    scenes: [],
  };

  try {
    const [user, courseList, ov, oc, ca] = await Promise.all([
      api.getMe(),
      api.listCourses(),
      api.getOverview(),
      api.getOnlineCount(),
      api.getCourseAnalytics("CS301"),
    ]);
    userName = user.display_name;
    courses = courseList.map((c) => c.code);
    overview = ov;
    online = oc.count;
    courseAnalytics = ca;
  } catch {
    courses = ["CS301", "PH201", "NT401"];
  }

  return (
    <>
      <Header userName={userName} />
      <main className="mx-auto max-w-7xl px-6 py-8 space-y-8">
        <AdaptiveNextWidget courseCode="CS301" />
        <DashboardClient          initialOverview={overview}
          initialOnline={online}
          initialCourse={courseAnalytics}
          courses={courses}
        />
      </main>
    </>
  );
}
