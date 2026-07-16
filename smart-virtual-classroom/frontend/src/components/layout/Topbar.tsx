import { Moon, Sun, ChevronDown, LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAppStore } from "@/store/useAppStore";
import { SUBJECTS } from "@/lib/constants";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export function Topbar() {
  const { user, subject, setSubject, darkMode, toggleDarkMode, logout } = useAppStore();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <header className="flex h-12 shrink-0 items-center justify-between border-b border-border bg-bg-surface px-4 md:px-6">
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-purple/20 text-purple-lt glow-purple">
            <span className="text-sm font-bold">VC</span>
          </div>
          <span className="hidden font-semibold sm:inline">VirtualCampus AI</span>
        </div>

        <div className="relative hidden sm:block">
          <select
            value={subject}
            onChange={(e) => setSubject(e.target.value)}
            className="h-8 appearance-none rounded-lg border border-border bg-bg-raised pl-3 pr-8 text-sm text-text-pri focus:border-purple focus:outline-none"
          >
            {SUBJECTS.map((s) => (
              <option key={s} value={s}>
                {s}
              </option>
            ))}
          </select>
          <ChevronDown className="pointer-events-none absolute right-2 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
        </div>
      </div>

      <div className="flex items-center gap-2">
        <Button variant="ghost" size="icon" onClick={toggleDarkMode} aria-label="Toggle theme">
          {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </Button>

        {user && (
          <button
            type="button"
            onClick={() => navigate("/profile")}
            className="flex items-center gap-2 rounded-lg px-2 py-1 transition-colors hover:bg-bg-raised"
          >
            <div
              className={cn(
                "flex h-8 w-8 items-center justify-center rounded-full bg-purple/30 text-xs font-semibold text-purple-lt",
              )}
            >
              {user.name
                .split(" ")
                .map((n) => n[0])
                .join("")
                .slice(0, 2)
                .toUpperCase()}
            </div>
            <span className="hidden text-sm md:inline">{user.name}</span>
          </button>
        )}

        <Button variant="ghost" size="icon" onClick={handleLogout} aria-label="Logout">
          <LogOut className="h-4 w-4" />
        </Button>
      </div>
    </header>
  );
}

export default Topbar;
