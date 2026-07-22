import { ArrowRight, Users } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { TOWER_FLOORS } from "@/data/towerFloors";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface TowerFloorsExplorerProps {
  activeFloorId: string;
  onSelectFloor: (floorId: string) => void;
}

export function TowerFloorsExplorer({ activeFloorId, onSelectFloor }: TowerFloorsExplorerProps) {
  const navigate = useNavigate();
  const activeFloor = TOWER_FLOORS.find((f) => f.id === activeFloorId) ?? TOWER_FLOORS[1];

  return (
    <div className="grid gap-6 lg:grid-cols-[220px_1fr]">
      {/* Vertical tower silhouette */}
      <div className="relative mx-auto flex w-full max-w-[220px] flex-col items-stretch gap-1 lg:mx-0">
        <p className="mb-2 text-center text-[10px] font-bold uppercase tracking-[0.3em] text-text-muted">
          Tower Floors
        </p>
        {[...TOWER_FLOORS].reverse().map((floor) => {
          const selected = floor.id === activeFloorId;
          return (
            <button
              key={floor.id}
              type="button"
              onClick={() => onSelectFloor(floor.id)}
              className={cn(
                "group relative overflow-hidden rounded-xl border px-3 py-4 text-left transition-all duration-300",
                selected
                  ? "border-purple/70 bg-purple/15 glow-purple scale-[1.02]"
                  : "border-border bg-bg-surface/80 hover:border-purple/40 hover:bg-bg-raised",
              )}
              style={selected ? { boxShadow: `0 0 24px ${floor.accent}33` } : undefined}
            >
              <div
                className="pointer-events-none absolute inset-0 opacity-20 transition-opacity group-hover:opacity-30"
                style={{
                  background: `linear-gradient(135deg, ${floor.accent}44, transparent)`,
                }}
              />
              <div className="relative flex items-center gap-2">
                <span className="text-xl">{floor.icon}</span>
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-wider text-text-muted">
                    Floor {floor.level}
                  </p>
                  <p className="text-sm font-semibold text-text-pri">{floor.name}</p>
                </div>
              </div>
              <p className="relative mt-1 flex items-center gap-1 text-[11px] text-teal">
                <Users className="h-3 w-3" />
                {floor.totalOnline} online
              </p>
            </button>
          );
        })}
        <div className="mt-1 h-4 rounded-b-2xl bg-gradient-to-b from-bg-raised to-bg-deep" />
      </div>

      {/* Active floor detail */}
      <div
        className="rounded-2xl border border-border bg-bg-surface/60 p-5 md:p-6"
        style={{ borderColor: `${activeFloor.accent}44` }}
      >
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-xs font-bold uppercase tracking-[0.25em]" style={{ color: activeFloor.accent }}>
              Floor {activeFloor.level} · {activeFloor.name}
            </p>
            <h2 className="mt-1 text-2xl font-bold text-text-pri">{activeFloor.tagline}</h2>
            <p className="mt-2 flex items-center gap-2 text-sm text-text-sec">
              <Users className="h-4 w-4 text-teal" />
              {activeFloor.totalOnline} students exploring this floor
            </p>
          </div>
          <Button
            variant="outline"
            className="border-purple/50"
            onClick={() => navigate("/campus")}
          >
            3D Campus View
            <ArrowRight className="h-4 w-4" />
          </Button>
        </div>

        <div className="mt-6 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {activeFloor.rooms.map((room) => (
            <div
              key={room.name}
              className="rounded-xl border border-border bg-bg-deep/60 p-4 transition-colors hover:border-purple/40"
            >
              <div className="flex items-start justify-between gap-2">
                <p className="font-medium text-text-pri">{room.name}</p>
                <span className="shrink-0 rounded-full bg-teal/15 px-2 py-0.5 text-[10px] font-semibold text-teal">
                  {room.online} in
                </span>
              </div>
              <p className="mt-1 text-xs text-text-sec">{room.status}</p>
              <Button
                size="sm"
                variant="ghost"
                className="mt-3 h-8 px-0 text-purple-lt hover:bg-transparent hover:text-purple-lt"
                onClick={() => {
                  if (room.name.includes("Interview") || room.name.includes("Boss")) {
                    navigate("/tutor");
                  } else if (room.name.includes("Code") || room.name.includes("Query")) {
                    navigate("/labs");
                  } else {
                    navigate("/classroom/main");
                  }
                }}
              >
                Enter room
                <ArrowRight className="h-3 w-3" />
              </Button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

export default TowerFloorsExplorer;
