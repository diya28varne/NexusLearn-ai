import { NavLink } from "react-router-dom";
import { BarChart3, Beaker, Bot, Map } from "lucide-react";
import { MAIN_TABS } from "@/lib/constants";
import { cn } from "@/lib/utils";

const iconMap = {
  Map,
  Bot,
  Beaker,
  BarChart3,
};

export function MainTabNav() {
  return (
    <nav className="border-b border-border bg-bg-surface px-4 md:px-8">
      <div className="mx-auto flex max-w-6xl gap-1 overflow-x-auto">
        {MAIN_TABS.map(({ to, label, icon }) => {
          const Icon = iconMap[icon];
          return (
            <NavLink
              key={to}
              to={to}
              end={to === "/dashboard"}
              className={({ isActive }) =>
                cn(
                  "relative flex shrink-0 items-center gap-2 px-4 py-3.5 text-sm font-medium transition-colors",
                  isActive ? "text-purple-lt" : "text-text-sec hover:text-text-pri",
                )
              }
            >
              {({ isActive }) => (
                <>
                  <Icon className="h-4 w-4" />
                  {label}
                  {isActive && (
                    <span className="absolute inset-x-2 bottom-0 h-0.5 rounded-full bg-purple-lt" />
                  )}
                </>
              )}
            </NavLink>
          );
        })}
      </div>
    </nav>
  );
}

export default MainTabNav;
