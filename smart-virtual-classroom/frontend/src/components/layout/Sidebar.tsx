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

export function MobileNav() {
  return (
    <nav className="fixed bottom-0 left-0 right-0 z-40 flex h-14 items-center justify-around border-t border-border bg-bg-surface md:hidden">
      {MAIN_TABS.map(({ to, label, icon }) => {
        const Icon = iconMap[icon];
        const short = label.split(" ")[0];
        return (
          <NavLink
            key={to}
            to={to}
            end={to === "/dashboard"}
            className={({ isActive }) =>
              cn(
                "flex flex-col items-center gap-0.5 px-2 py-1 text-[10px] transition-colors",
                isActive ? "text-purple-lt" : "text-text-muted",
              )
            }
          >
            <Icon className="h-5 w-5" />
            <span>{short}</span>
          </NavLink>
        );
      })}
    </nav>
  );
}

export default MobileNav;
