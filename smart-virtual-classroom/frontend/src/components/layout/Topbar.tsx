import { Flame, LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAppStore } from "@/store/useAppStore";
import { CAMPUS_METRICS, COURSES, type CourseCode } from "@/lib/constants";
import { DEMO_GAMIFICATION } from "@/data/gamification";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export function Topbar() {
  const { user, courseCode, setCourseCode, logout } = useAppStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const initials =
    user?.name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .slice(0, 2)
      .toUpperCase() ?? "VC";

  return (
    <header className="flex h-14 shrink-0 items-center justify-between border-b border-border bg-bg-surface px-4 md:px-8">
      <div className="flex min-w-0 items-center gap-3">
        <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-purple to-purple/60 text-sm font-bold text-white glow-purple">
          V
        </div>
        <span className="truncate font-semibold text-text-pri">VirtualCampus AI</span>
      </div>

      <div className="hidden items-center gap-2 md:flex">
        {COURSES.map((code) => (
          <button
            key={code}
            type="button"
            onClick={() => setCourseCode(code as CourseCode)}
            className={cn(
              "rounded-full px-4 py-1.5 text-sm font-medium transition-all",
              courseCode === code
                ? "bg-purple text-white glow-purple"
                : "bg-bg-raised text-text-sec hover:text-text-pri",
            )}
          >
            {code}
          </button>
        ))}
      </div>

      <div className="flex items-center gap-3">
        <div
          className="hidden items-center gap-1.5 rounded-full border border-amber/30 bg-amber/10 px-2.5 py-1 md:flex"
          title="Study streak"
        >
          <Flame className="h-3.5 w-3.5 text-amber" />
          <span className="text-xs font-bold text-amber">{DEMO_GAMIFICATION.streakDays}d</span>
        </div>
        <div className="hidden items-center gap-2 sm:flex">
          <span className="relative flex h-2 w-2">
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-teal opacity-60" />
            <span className="relative inline-flex h-2 w-2 rounded-full bg-teal" />
          </span>
          <span className="text-sm text-text-sec">{CAMPUS_METRICS.headerOnline} online</span>
        </div>

        {user && (
          <button
            type="button"
            onClick={() => navigate("/profile")}
            className="flex h-9 w-9 items-center justify-center rounded-full bg-purple/30 text-xs font-semibold text-purple-lt transition-colors hover:bg-purple/40"
            title={user.name}
          >
            {initials}
          </button>
        )}

        <Button variant="ghost" size="icon" onClick={handleLogout} aria-label="Logout" className="hidden sm:flex">
          <LogOut className="h-4 w-4" />
        </Button>
      </div>
    </header>
  );
}

export default Topbar;
