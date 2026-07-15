import type { SceneEngagement } from "@/types/api";
import { EnterButton } from "./EnterButton";

interface SceneCardProps {
  courseCode: string;
  scene: SceneEngagement;
}

const SCENE_ICONS: Record<string, string> = {
  main_tower: "🏛️",
  lecture_hall: "🎓",
  tech_lab: "🔬",
  library: "📚",
};

export function SceneCard({ courseCode, scene }: SceneCardProps) {
  const icon = SCENE_ICONS[scene.scene_id] ?? "🌐";
  const occupancyPct = Math.round(
    (scene.current_occupancy / Math.max(scene.max_capacity, 1)) * 100,
  );
  const statusColor =
    scene.booking_status === "full"
      ? "text-red-400"
      : scene.booking_status === "open"
        ? "text-campus-success"
        : "text-campus-warn";

  return (
    <article className="flex flex-col rounded-xl border border-white/10 bg-campus-card p-5 shadow-lg transition hover:border-campus-accent/40">
      <div className="mb-3 flex items-start justify-between">
        <span className="text-3xl">{icon}</span>
        <span className={`text-xs font-medium uppercase ${statusColor}`}>
          {scene.booking_status}
        </span>
      </div>
      <h3 className="text-lg font-semibold text-white">{scene.display_name}</h3>
      <p className="mt-1 text-sm text-slate-400">
        {scene.current_occupancy} / {scene.max_capacity} students
      </p>
      <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-800">
        <div
          className="h-full rounded-full bg-gradient-to-r from-campus-accent to-campus-glow"
          style={{ width: `${occupancyPct}%` }}
        />
      </div>
      <div className="mt-4">
        <EnterButton courseCode={courseCode} sceneId={scene.scene_id} />
      </div>
    </article>
  );
}
