import { useNavigate } from "react-router-dom";
import { Map, Bot, Beaker, TrendingUp } from "lucide-react";
import { useAppStore } from "@/store/useAppStore";
import { AITutor } from "@/components/tutor/AITutor";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

const courses = [
  { id: "ds", name: "Data Structures", progress: 72, color: "bg-purple" },
  { id: "algo", name: "Algorithms", progress: 58, color: "bg-teal" },
  { id: "net", name: "Computer Networks", progress: 45, color: "bg-amber" },
];

const recentActivity = [
  { action: "Completed Merge Sort lab", time: "2h ago" },
  { action: "Asked AI about recursion", time: "5h ago" },
  { action: "Joined Classroom session", time: "Yesterday" },
  { action: "Quiz score: 85% on Trees", time: "2 days ago" },
];

export function Dashboard() {
  const navigate = useNavigate();
  const user = useAppStore((s) => s.user);

  return (
    <div className="grid gap-6 p-4 md:p-6 lg:grid-cols-3">
      <div className="space-y-6 lg:col-span-2">
        <div>
          <h1 className="text-2xl font-bold">Welcome back, {user?.name?.split(" ")[0] ?? "Student"}</h1>
          <p className="text-text-sec">Your virtual campus awaits</p>
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <Button variant="secondary" className="h-auto flex-col gap-2 py-4" onClick={() => navigate("/campus")}>
            <Map className="h-6 w-6 text-purple-lt" />
            Enter Campus
          </Button>
          <Button variant="secondary" className="h-auto flex-col gap-2 py-4" onClick={() => navigate("/tutor")}>
            <Bot className="h-6 w-6 text-teal" />
            AI Tutor
          </Button>
          <Button variant="secondary" className="h-auto flex-col gap-2 py-4" onClick={() => navigate("/labs")}>
            <Beaker className="h-6 w-6 text-amber" />
            Virtual Labs
          </Button>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>Your Courses</CardTitle>
            <CardDescription>Track progress across enrolled subjects</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {courses.map((c) => (
              <div key={c.id}>
                <div className="mb-1 flex justify-between text-sm">
                  <span>{c.name}</span>
                  <span className="text-text-sec">{c.progress}%</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-bg-raised">
                  <div
                    className={`h-full rounded-full ${c.color} transition-all duration-500`}
                    style={{ width: `${c.progress}%` }}
                  />
                </div>
              </div>
            ))}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <TrendingUp className="h-5 w-5 text-teal" />
              Recent Activity
            </CardTitle>
          </CardHeader>
          <CardContent>
            <ul className="space-y-3">
              {recentActivity.map((a) => (
                <li key={a.action} className="flex items-center justify-between border-b border-border pb-2 last:border-0">
                  <span className="text-sm">{a.action}</span>
                  <span className="text-xs text-text-muted">{a.time}</span>
                </li>
              ))}
            </ul>
          </CardContent>
        </Card>
      </div>

      <div className="lg:col-span-1">
        <Card className="overflow-hidden">
          <CardHeader className="pb-2">
            <CardTitle className="text-base">Quick AI Chat</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <AITutor compact />
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default Dashboard;
