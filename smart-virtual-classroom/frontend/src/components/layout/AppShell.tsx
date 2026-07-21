import { Outlet } from "react-router-dom";
import { MobileNav } from "@/components/layout/Sidebar";
import { MainTabNav } from "@/components/layout/MainTabNav";
import { Topbar } from "@/components/layout/Topbar";
import { TooltipProvider } from "@/components/ui/tooltip";
import { useFocusMode } from "@/hooks/useFocusMode";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export function AppShell() {
  const { inactive, dismiss } = useFocusMode();

  return (
    <TooltipProvider delayDuration={200}>
      <div className="flex h-screen flex-col overflow-hidden bg-bg-deep">
        <Topbar />
        <MainTabNav />
        <main
          className={cn(
            "relative min-h-0 flex-1 overflow-y-auto pb-16 md:pb-0 transition-all duration-300",
            inactive && "focus-blur",
          )}
        >
          <Outlet />
        </main>
        <MobileNav />

        {inactive && (
          <div className="fixed inset-0 z-50 flex items-center justify-center bg-bg-deep/80 backdrop-blur-sm">
            <div className="mx-4 max-w-sm rounded-xl border border-border bg-bg-surface p-8 text-center glow-purple">
              <h2 className="text-xl font-semibold">Still there?</h2>
              <p className="mt-2 text-sm text-text-sec">
                You&apos;ve been inactive for 10 minutes. Click below to resume your session.
              </p>
              <Button className="mt-6 w-full" onClick={dismiss}>
                I&apos;m back
              </Button>
            </div>
          </div>
        )}
      </div>
    </TooltipProvider>
  );
}

export default AppShell;
