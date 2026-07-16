import { useQuery } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  Cell,
} from "recharts";
import { apiFetch } from "@/lib/api";
import { useAppStore } from "@/store/useAppStore";
import { SkillRadar } from "@/components/analytics/SkillRadar";
import { ActivityHeatmap } from "@/components/analytics/ActivityHeatmap";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import type { AnalyticsData } from "@/types";
import { cn } from "@/lib/utils";

export function Analytics() {
  const user = useAppStore((s) => s.user);
  const navigate = useNavigate();

  const { data, isLoading, error } = useQuery({
    queryKey: ["analytics", user?.id],
    queryFn: () => apiFetch<AnalyticsData>(`/api/analytics/${user!.id}`),
    enabled: !!user?.id,
  });

  if (isLoading) {
    return (
      <div className="space-y-4 p-6">
        <Skeleton className="h-8 w-48" />
        <div className="grid gap-4 md:grid-cols-2">
          <Skeleton className="h-64" />
          <Skeleton className="h-64" />
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="p-6 text-center text-coral">
        Failed to load analytics. Ensure the backend is running.
      </div>
    );
  }

  const barColor = (pct: number) => {
    if (pct < 50) return "#D85A30";
    if (pct < 75) return "#EF9F27";
    return "#1D9E75";
  };

  return (
    <div className="space-y-6 p-4 md:p-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Learning Analytics</h1>
          <p className="text-text-sec">Focus score: {data.focusScore}%</p>
        </div>
      </div>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Skill Mastery</CardTitle>
            <CardDescription>Your scores vs class average</CardDescription>
          </CardHeader>
          <CardContent>
            <SkillRadar student={data.skillScores} average={data.classAverage ?? undefined} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Weekly Activity</CardTitle>
            <CardDescription>Study minutes heatmap</CardDescription>
          </CardHeader>
          <CardContent>
            <ActivityHeatmap data={data.weeklyActivity} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>AI Interaction Timeline</CardTitle>
            <CardDescription>Questions asked per day</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={220}>
              <LineChart data={data.aiTimeline}>
                <CartesianGrid stroke="#2a2850" />
                <XAxis dataKey="date" tick={{ fill: "#8884b0", fontSize: 10 }} />
                <YAxis tick={{ fill: "#8884b0", fontSize: 10 }} />
                <Tooltip
                  contentStyle={{ background: "#0d0d1f", border: "1px solid #2a2850" }}
                />
                <Line type="monotone" dataKey="count" stroke="#534AB7" strokeWidth={2} dot={{ fill: "#534AB7" }} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Topic Difficulty</CardTitle>
            <CardDescription>Sorted by mastery %</CardDescription>
          </CardHeader>
          <CardContent>
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={data.topicDifficulty} layout="vertical">
                <CartesianGrid stroke="#2a2850" horizontal={false} />
                <XAxis type="number" domain={[0, 100]} tick={{ fill: "#8884b0", fontSize: 10 }} />
                <YAxis type="category" dataKey="topic" width={100} tick={{ fill: "#8884b0", fontSize: 10 }} />
                <Bar dataKey="percent" radius={[0, 4, 4, 0]}>
                  {data.topicDifficulty.map((entry, i) => (
                    <Cell key={i} fill={barColor(entry.percent)} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Smart Recommendations</CardTitle>
          <CardDescription>Focus on these topics next</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {data.recommendations.map((rec) => (
              <div key={rec.topic} className="rounded-xl border border-border bg-bg-raised p-4">
                <h3 className="font-medium">{rec.topic}</h3>
                <p className="text-sm text-text-sec">{rec.subject}</p>
                <div className="mt-2 h-2 overflow-hidden rounded-full bg-bg-deep">
                  <div
                    className="h-full rounded-full bg-purple"
                    style={{ width: `${rec.mastery}%` }}
                  />
                </div>
                <p className="mt-1 text-xs text-text-muted">{rec.mastery}% mastery</p>
                <div className="mt-3 flex gap-2">
                  <Button size="sm" variant="secondary" onClick={() => navigate("/labs")}>
                    Start Lab
                  </Button>
                  <Button size="sm" onClick={() => navigate("/tutor")}>
                    Ask AI
                  </Button>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Quiz Performance History</CardTitle>
        </CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border text-left text-text-sec">
                <th className="pb-2 pr-4">Date</th>
                <th className="pb-2 pr-4">Subject</th>
                <th className="pb-2 pr-4">Score</th>
                <th className="pb-2 pr-4">Time</th>
                <th className="pb-2">Trend</th>
              </tr>
            </thead>
            <tbody>
              {data.quizHistory.map((q) => (
                <tr
                  key={q.id}
                  className={cn(
                    "border-b border-border/50",
                    q.trend === "up" && "bg-teal/5",
                    q.trend === "down" && "bg-coral/5",
                  )}
                >
                  <td className="py-2 pr-4">{q.takenAt.slice(0, 10)}</td>
                  <td className="py-2 pr-4">{q.subject}</td>
                  <td className="py-2 pr-4">
                    {q.score}/{q.totalQuestions}
                  </td>
                  <td className="py-2 pr-4">{q.timeTaken}s</td>
                  <td className="py-2">
                    {q.trend === "up" ? "↑" : q.trend === "down" ? "↓" : "→"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}

export default Analytics;
