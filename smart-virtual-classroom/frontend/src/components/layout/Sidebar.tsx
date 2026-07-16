import { NavLink } from "react-router-dom";
import {
  BarChart3,
  Beaker,
  BookOpen,
  Bot,
  GraduationCap,
  LayoutDashboard,
  Map,
  User,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";

const navItems = [
  { to: "/dashboard", icon: LayoutDashboard, label: "Dashboard" },
  { to: "/campus", icon: Map, label: "Campus" },
  { to: "/classroom/main", icon: GraduationCap, label: "Classroom" },
  { to: "/tutor", icon: Bot, label: "AI Tutor" },
  { to: "/labs", icon: Beaker, label: "Labs" },
  { to: "/analytics", icon: BarChart3, label: "Analytics" },
  { to: "/notes", icon: BookOpen, label: "Notes" },
  { to: "/profile", icon: User, label: "Profile" },
];

export function Sidebar() {
  return (
    <aside className="hidden md:flex h-full w-14 flex-col items-center gap-1 border-r border-border bg-bg-surface py-3">
      {navItems.map(({ to, icon: Icon, label }) => (
        <Tooltip key={to}>
          <TooltipTrigger asChild>
            <NavLink
              to={to}
              className={({ isActive }) =>
                cn(
                  "flex h-10 w-10 items-center justify-center rounded-lg transition-all duration-150",
                  isActive
                    ? "bg-purple/20 text-purple-lt glow-purple"
                    : "text-text-sec hover:bg-bg-raised hover:text-text-pri",
                )
              }
            >
              <Icon className="h-5 w-5" />
            </NavLink>
          </TooltipTrigger>
          <TooltipContent side="right">{label}</TooltipContent>
        </Tooltip>
      ))}
    </aside>
  );
}

export function MobileNav() {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 flex h-14 items-center justify-around border-t border-border bg-bg-surface md:hidden">
      {navItems.slice(0, 5).map(({ to, icon: Icon, label }) => (
        <NavLink
          key={to}
          to={to}
          className={({ isActive }) =>
            cn(
              "flex flex-col items-center gap-0.5 px-2 py-1 text-[10px] transition-colors",
              isActive ? "text-purple-lt" : "text-text-muted",
            )
          }
        >
          <Icon className="h-5 w-5" />
          <span>{label.split(" ")[0]}</span>
        </NavLink>
      ))}
    </nav>
  );
}

export default Sidebar;
