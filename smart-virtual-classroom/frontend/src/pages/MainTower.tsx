import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { getMainTowerRoadmaps } from "@/data/subjectRoadmaps";
import { TOWER_FLOORS } from "@/data/towerFloors";
import { TowerFloorsExplorer } from "@/components/tower/TowerFloorsExplorer";
import { SubjectRoadmapHub } from "@/components/tower/SubjectRoadmapHub";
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
          <p className="text-xs font-bold uppercase tracking-[0.4em] text-purple-lt">
            ◆ Main Tower ◆
          </p>
          <h1 className="mt-2 bg-gradient-to-r from-text-pri via-purple-lt to-teal bg-clip-text text-3xl font-black uppercase tracking-tight text-transparent md:text-4xl">
            Placement Quest Map
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-text-sec">
            Explore tower floors, pick a skill track — DSA, OS, CN, DBMS, SQL, or Aptitude — and
            clear quests to level up for interviews.
          </p>
          <div className="pointer-events-none absolute right-0 top-0 hidden h-48 w-32 opacity-15 lg:block">
            <div className="mx-auto h-full w-20 rounded-t-full bg-gradient-to-b from-purple to-transparent" />
          </div>
        </div>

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
