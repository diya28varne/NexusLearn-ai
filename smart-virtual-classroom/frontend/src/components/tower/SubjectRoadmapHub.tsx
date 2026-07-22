import { useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import type { MainTowerRoadmaps, RoadmapStep, SubjectRoadmap } from "@/types/tower";
import { cn } from "@/lib/utils";

const SUBJECT_META: Record<string, { icon: string; rank: string; labRoute?: string }> = {
  dsa: { icon: "⚔️", rank: "Code Knight", labRoute: "/labs/sorting" },
  os: { icon: "🖥️", rank: "Kernel Runner" },
  cn: { icon: "🌐", rank: "Net Scout", labRoute: "/labs/network" },
  dbms: { icon: "🗄️", rank: "Data Keeper" },
  sql: { icon: "📊", rank: "Query Mage" },
  aptitude: { icon: "🧠", rank: "Logic Sage", labRoute: "/labs/logic" },
};

const STATUS_META: Record<
  string,
  { label: string; icon: string; ring: string; bg: string }
> = {
  completed: {
    label: "CLEARED",
    icon: "★",
    ring: "ring-teal/80",
    bg: "bg-teal/20 border-teal/60",
  },
  in_progress: {
    label: "ACTIVE",
    icon: "▶",
    ring: "ring-amber-400/90",
    bg: "bg-amber-500/20 border-amber-400/60",
  },
  available: {
    label: "READY",
    icon: "!",
    ring: "ring-purple-lt/80",
    bg: "bg-purple/15 border-purple/50",
  },
  locked: {
    label: "LOCKED",
    icon: "🔒",
    ring: "ring-border",
    bg: "bg-bg-raised/40 border-border",
  },
};

function xpFromSubject(subject: SubjectRoadmap): number {
  return subject.steps.reduce((sum, step) => {
    if (step.status === "completed") return sum + step.estimated_hours * 100;
    if (step.status === "in_progress") return sum + step.estimated_hours * 50;
    return sum;
  }, 0);
}

function QuestNode({
  step,
  index,
  subjectColor,
  isLast,
  onActivate,
}: {
  step: RoadmapStep;
  index: number;
  subjectColor: string;
  isLast: boolean;
  onActivate: () => void;
}) {
  const meta = STATUS_META[step.status] ?? STATUS_META.locked;
  const active = step.status === "in_progress" || step.status === "available";
  const clickable = step.status !== "locked";

  return (
    <div className="flex shrink-0 flex-col items-center">
      <button
        type="button"
        disabled={!clickable}
        onClick={onActivate}
        className={cn(
          "relative flex h-16 w-16 items-center justify-center rounded-2xl border-2 text-lg font-bold transition-transform",
          meta.ring,
          meta.bg,
          active && "tower-quest-pulse",
          clickable && "cursor-pointer hover:scale-105",
          !clickable && "cursor-not-allowed opacity-60",
        )}
        style={
          step.status === "completed"
            ? { boxShadow: `0 0 20px ${subjectColor}55` }
            : undefined
        }
      >
        <span className="text-white/90">{meta.icon}</span>
        <span
          className="absolute -right-2 -top-2 flex h-6 w-6 items-center justify-center rounded-full text-[10px] font-black text-white"
          style={{ backgroundColor: subjectColor }}
        >
          {index + 1}
        </span>
      </button>
      <p className="mt-2 max-w-[110px] text-center text-[11px] font-semibold leading-tight text-text-pri">
        {step.title}
      </p>
      <p className="mt-0.5 text-[10px] uppercase tracking-wide text-text-muted">
        {meta.label} · {step.estimated_hours}h
      </p>
      {!isLast && (
        <div
          className="my-3 h-8 w-1 rounded-full opacity-60"
          style={{
            background: `linear-gradient(to bottom, ${subjectColor}, transparent)`,
          }}
        />
      )}
    </div>
  );
}

function SkillTreePanel({ subject }: { subject: SubjectRoadmap }) {
  const navigate = useNavigate();
  const meta = SUBJECT_META[subject.subject_key] ?? { icon: "🎮", rank: "Adventurer" };

  const handleQuest = (step: RoadmapStep) => {
    if (step.status === "locked") return;
    const params = new URLSearchParams({
      subject: subject.display_name,
      topic: step.title,
    });
    if (meta.labRoute && subject.subject_key === "dsa") {
      navigate(meta.labRoute);
      return;
    }
    if (meta.labRoute) {
      navigate(meta.labRoute);
      return;
    }
    navigate(`/tutor?${params.toString()}`);
  };

  return (
    <section
      className="relative overflow-hidden rounded-2xl border border-border bg-bg-surface/80 p-6 backdrop-blur-md"
      style={{ borderColor: `${subject.color}44` }}
    >
      <div
        className="pointer-events-none absolute inset-0 opacity-20"
        style={{
          background: `radial-gradient(circle at 50% 0%, ${subject.color}, transparent 70%)`,
        }}
      />

      <div className="relative flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs font-bold uppercase tracking-[0.25em] text-text-muted">
            Quest Line · {meta.rank}
          </p>
          <h3 className="mt-1 flex items-center gap-2 text-2xl font-bold text-text-pri">
            <span className="tower-float text-3xl">{meta.icon}</span>
            {subject.display_name}
          </h3>
          <p className="mt-1 max-w-xl text-sm text-text-sec">{subject.description}</p>
        </div>
        <div className="rounded-xl border border-border bg-bg-deep/60 px-4 py-3 text-right">
          <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted">
            Track Progress
          </p>
          <p className="text-3xl font-black" style={{ color: subject.color }}>
            {subject.progress_percent}%
          </p>
          {subject.recommended_next && (
            <p className="mt-1 text-xs text-purple-lt">
              ► Next quest: {subject.recommended_next}
            </p>
          )}
        </div>
      </div>

      <div className="relative mt-6 h-3 overflow-hidden rounded-full bg-bg-raised ring-1 ring-border">
        <div
          className="tower-xp-bar h-full rounded-full transition-all duration-700"
          style={{
            width: `${subject.progress_percent}%`,
            backgroundColor: subject.color,
            boxShadow: `0 0 16px ${subject.color}88`,
          }}
        />
      </div>

      <div className="relative mt-8 flex gap-2 overflow-x-auto pb-4 pt-2">
        {subject.steps.map((step, i) => (
          <QuestNode
            key={step.step_key}
            step={step}
            index={i}
            subjectColor={subject.color}
            isLast={i === subject.steps.length - 1}
            onActivate={() => handleQuest(step)}
          />
        ))}
      </div>
    </section>
  );
}

function SubjectPortal({
  subject,
  selected,
  onSelect,
}: {
  subject: SubjectRoadmap;
  selected: boolean;
  onSelect: () => void;
}) {
  const meta = SUBJECT_META[subject.subject_key] ?? { icon: "🎮", rank: "Track" };

  return (
    <button
      type="button"
      onClick={onSelect}
      className={cn(
        "group relative overflow-hidden rounded-2xl border p-4 text-left transition-all duration-300 hover:scale-[1.02] hover:-translate-y-0.5",
        selected
          ? "border-purple/50 bg-purple/10 ring-2 ring-purple/40"
          : "border-border bg-bg-surface/80 hover:border-purple/30",
      )}
      style={{
        boxShadow: selected ? `0 0 32px ${subject.color}33` : undefined,
      }}
    >
      <div
        className="pointer-events-none absolute -right-4 -top-4 h-24 w-24 rounded-full opacity-30 blur-2xl transition group-hover:opacity-50"
        style={{ backgroundColor: subject.color }}
      />
      <div className="relative">
        <div className="flex items-center justify-between">
          <span className="text-3xl">{meta.icon}</span>
          <span
            className="rounded-full px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider text-white/90"
            style={{ backgroundColor: `${subject.color}99` }}
          >
            Lv.{Math.max(1, Math.round(subject.progress_percent / 20))}
          </span>
        </div>
        <p className="mt-3 text-lg font-bold uppercase tracking-wide text-text-pri">
          {subject.display_name}
        </p>
        <p className="text-[10px] font-semibold uppercase tracking-widest text-text-muted">
          {meta.rank}
        </p>
        <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-bg-raised">
          <div
            className="h-full rounded-full transition-all"
            style={{ width: `${subject.progress_percent}%`, backgroundColor: subject.color }}
          />
        </div>
        <p className="mt-2 text-xs font-bold" style={{ color: subject.color }}>
          {subject.progress_percent}% synced
        </p>
      </div>
    </button>
  );
}

interface SubjectRoadmapHubProps {
  data: MainTowerRoadmaps;
  floorSubjectKeys: string[];
}

export function SubjectRoadmapHub({ data, floorSubjectKeys }: SubjectRoadmapHubProps) {
  const navigate = useNavigate();
  const filtered = data.subjects.filter((s) => floorSubjectKeys.includes(s.subject_key));
  const [selected, setSelected] = useState(filtered[0]?.subject_key ?? "dsa");

  useEffect(() => {
    if (!floorSubjectKeys.includes(selected)) {
      setSelected(filtered[0]?.subject_key ?? "dsa");
    }
  }, [floorSubjectKeys, filtered, selected]);

  const activeSubject = filtered.find((s) => s.subject_key === selected) ?? filtered[0];

  const stats = useMemo(() => {
    const totalXp = filtered.reduce((s, sub) => s + xpFromSubject(sub), 0);
    const cleared = filtered.reduce(
      (s, sub) => s + sub.steps.filter((st) => st.status === "completed").length,
      0,
    );
    const level = Math.max(1, Math.floor(totalXp / 500) + 1);
    return { totalXp, cleared, level };
  }, [filtered]);

  if (filtered.length === 0) {
    return (
      <p className="rounded-xl border border-border bg-bg-surface p-6 text-sm text-text-sec">
        No skill tracks on this floor.
      </p>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-stretch gap-3 rounded-2xl border border-purple/20 bg-gradient-to-r from-bg-surface via-bg-raised/40 to-bg-surface p-4">
        <div className="flex min-w-[120px] flex-col justify-center rounded-xl border border-border bg-bg-deep/60 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-purple-lt">Level</p>
          <p className="text-3xl font-black text-text-pri">{stats.level}</p>
        </div>
        <div className="flex min-w-[140px] flex-col justify-center rounded-xl border border-border bg-bg-deep/60 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-amber">Total XP</p>
          <p className="text-2xl font-black text-text-pri">{stats.totalXp.toLocaleString()}</p>
        </div>
        <div className="flex min-w-[140px] flex-col justify-center rounded-xl border border-border bg-bg-deep/60 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-teal">Quests Cleared</p>
          <p className="text-2xl font-black text-text-pri">{stats.cleared}</p>
        </div>
        <div className="flex flex-1 flex-col justify-center rounded-xl border border-border bg-bg-deep/40 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-text-muted">
            Main Tower · {data.course_code}
          </p>
          <p className="text-sm text-text-sec">
            Clear quests to unlock labs and AI tutor sessions for each subject.
          </p>
        </div>
      </div>

      <div>
        <p className="mb-3 text-xs font-bold uppercase tracking-[0.3em] text-purple-lt">
          ◆ Choose Your Skill Track ◆
        </p>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {filtered.map((s) => (
            <SubjectPortal
              key={s.subject_key}
              subject={s}
              selected={selected === s.subject_key}
              onSelect={() => setSelected(s.subject_key)}
            />
          ))}
        </div>
      </div>

      {activeSubject && <SkillTreePanel subject={activeSubject} />}

      <div className="flex flex-wrap gap-3 border-t border-border pt-6">
        <button
          type="button"
          onClick={() => navigate("/labs")}
          className="rounded-xl border-2 border-teal/50 bg-teal/20 px-5 py-2.5 text-sm font-bold uppercase tracking-wide text-text-pri transition hover:scale-105"
        >
          ⚔ Enter Training Ground
        </button>
        <button
          type="button"
          onClick={() => navigate("/tutor")}
          className="rounded-xl border-2 border-purple/40 bg-purple/20 px-5 py-2.5 text-sm font-bold uppercase tracking-wide text-text-pri transition hover:scale-105"
        >
          🤖 AI Tutor Session
        </button>
        <button
          type="button"
          onClick={() => navigate("/dashboard")}
          className="rounded-xl border border-border bg-bg-surface px-5 py-2.5 text-sm font-semibold text-text-sec transition hover:bg-bg-raised"
        >
          ← Exit to Campus
        </button>
      </div>
    </div>
  );
}

export default SubjectRoadmapHub;
