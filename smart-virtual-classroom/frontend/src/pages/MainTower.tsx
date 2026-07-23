import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { Crown, Flame } from "lucide-react";
import { getMainTowerRoadmaps } from "@/data/subjectRoadmaps";
import { TOWER_FLOORS } from "@/data/towerFloors";
import { DEMO_GAMIFICATION } from "@/data/gamification";
import { TowerFloorsExplorer } from "@/components/tower/TowerFloorsExplorer";
import { SubjectRoadmapHub } from "@/components/tower/SubjectRoadmapHub";
import { StreakWidget, DailyGoalWidget, AchievementBadges } from "@/components/widgets/GamificationWidgets";
import { QuickActionWidgets } from "@/components/widgets/QuickActionWidgets";
import { useAppStore } from "@/store/useAppStore";

export function MainTower() {
  const courseCode = useAppStore((s) => s.courseCode);
  const [activeFloorId, setActiveFloorId] = useState("core");

  const roadmaps = useMemo(() => getMainTowerRoadmaps(courseCode), [courseCode]);
  const activeFloor = TOWER_FLOORS.find((f) => f.id === activeFloorId) ?? TOWER_FLOORS[1];

  return (
    <div className="tower-grid-bg min-h-full">
      <div className="mx-auto max-w-6xl space-y-8 p-4 md:p-8">
        <div className="relative">
          <div className="flex flex-wrap items-start gap-3">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-purple/20 glow-purple">
              <Crown className="h-6 w-6 text-purple-lt" />
            </div>
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.4em] text-purple-lt">
                ◆ Main Tower ◆
              </p>
              <h1 className="mt-1 bg-gradient-to-r from-text-pri via-purple-lt to-teal bg-clip-text text-3xl font-black uppercase tracking-tight text-transparent md:text-4xl">
                Placement Quest Map
              </h1>
            </div>
          </div>
          <p className="mt-3 flex items-center gap-2 max-w-2xl text-sm text-text-sec">
            <Flame className="h-4 w-4 shrink-0 text-amber" />
            {DEMO_GAMIFICATION.streakDays}-day streak active · {DEMO_GAMIFICATION.questsClearedToday} quests cleared today
          </p>
          <p className="mt-1 max-w-2xl text-sm text-text-sec">
            Explore tower floors, pick a skill track — DSA, OS, CN, DBMS, SQL, or Aptitude — and
            clear quests to level up for interviews.
          </p>
          <div className="pointer-events-none absolute right-0 top-0 hidden h-48 w-32 opacity-15 lg:block">
            <div className="mx-auto h-full w-20 rounded-t-full bg-gradient-to-b from-purple to-transparent" />
          </div>
        </div>

        <div className="grid gap-4 lg:grid-cols-3">
          <StreakWidget compact />
          <DailyGoalWidget />
          <AchievementBadges />
        </div>

        <QuickActionWidgets />

        <section>
          <h2 className="mb-4 text-lg font-semibold text-text-pri">Tower Floors Explorer</h2>
          <TowerFloorsExplorer
            activeFloorId={activeFloorId}
            onSelectFloor={setActiveFloorId}
          />
        </section>

        <section>
          <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
            <div>
              <h2 className="text-lg font-semibold text-text-pri">Subject Roadmap Hub</h2>
              <p className="text-sm text-text-sec">
                Skill tracks on {activeFloor.name} · {activeFloor.subjects.length} subjects
              </p>
            </div>
            <Link to="/campus" className="text-sm text-purple-lt hover:underline">
              Open 3D campus →
            </Link>
          </div>
          <SubjectRoadmapHub data={roadmaps} floorSubjectKeys={activeFloor.subjects} />
        </section>
      </div>
    </div>
  );
}

export default MainTower;
