"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import type { MainTowerRoadmaps, RoadmapStep, SubjectRoadmap } from "@/types/campus";

const SUBJECT_META: Record<string, { icon: string; rank: string }> = {
  dsa: { icon: "⚔️", rank: "Code Knight" },
  os: { icon: "🖥️", rank: "Kernel Runner" },
  cn: { icon: "🌐", rank: "Net Scout" },
  dbms: { icon: "🗄️", rank: "Data Keeper" },
  sql: { icon: "📊", rank: "Query Mage" },
  aptitude: { icon: "🧠", rank: "Logic Sage" },
};

const STATUS_META: Record<
  string,
  { label: string; icon: string; ring: string; bg: string }
> = {
  completed: {
    label: "CLEARED",
    icon: "★",
    ring: "ring-emerald-400/80",
    bg: "bg-emerald-500/20 border-emerald-400/60",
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
    ring: "ring-cyan-400/80",
    bg: "bg-cyan-500/15 border-cyan-400/50",
  },
  locked: {
    label: "LOCKED",
    icon: "🔒",
    ring: "ring-slate-600/50",
    bg: "bg-slate-800/40 border-slate-600/40",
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
}: {
  step: RoadmapStep;
  index: number;
  subjectColor: string;
  isLast: boolean;
}) {
  const meta = STATUS_META[step.status] ?? STATUS_META.locked;
  const active = step.status === "in_progress" || step.status === "available";

  return (
    <div className="flex flex-col items-center shrink-0">
      <div
        className={`relative flex h-16 w-16 items-center justify-center rounded-2xl border-2 font-bold text-lg ring-2 ${meta.ring} ${meta.bg} ${
          active ? "game-quest-pulse" : ""
        }`}
        style={
          step.status === "completed"
            ? { boxShadow: `0 0 20px ${subjectColor}55` }
            : undefined
        }
      >
        <span className="text-white/90">{meta.icon}</span>
        <span
          className="absolute -top-2 -right-2 flex h-6 w-6 items-center justify-center rounded-full text-[10px] font-black text-white"
          style={{ backgroundColor: subjectColor }}
        >
          {index + 1}
        </span>
      </div>
      <p className="mt-2 max-w-[110px] text-center text-[11px] font-semibold leading-tight text-white">
        {step.title}
      </p>
      <p className="mt-0.5 text-[10px] uppercase tracking-wide text-slate-500">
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
  const meta = SUBJECT_META[subject.subject_key] ?? { icon: "🎮", rank: "Adventurer" };

  return (
    <section
      className="game-glow relative overflow-hidden rounded-2xl border border-white/15 bg-black/40 p-6 backdrop-blur-md"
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
          <p className="text-xs font-bold uppercase tracking-[0.25em] text-slate-400">
            Quest Line · {meta.rank}
          </p>
          <h3 className="mt-1 flex items-center gap-2 text-2xl font-black text-white">
            <span className="game-float text-3xl">{meta.icon}</span>
            {subject.display_name}
          </h3>
          <p className="mt-1 max-w-xl text-sm text-slate-400">{subject.description}</p>
        </div>
        <div className="rounded-xl border border-white/10 bg-black/30 px-4 py-3 text-right">
          <p className="text-[10px] font-bold uppercase tracking-widest text-slate-500">
            Track Progress
          </p>
          <p className="text-3xl font-black" style={{ color: subject.color }}>
            {subject.progress_percent}%
          </p>
          {subject.recommended_next && (
            <p className="mt-1 text-xs text-cyan-300">
              ► Next quest: {subject.recommended_next}
            </p>
          )}
        </div>
      </div>

      <div className="relative mt-6 h-3 overflow-hidden rounded-full bg-slate-900 ring-1 ring-white/10">
        <div
          className="game-xp-bar h-full rounded-full transition-all duration-700"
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
      className={`group relative overflow-hidden rounded-2xl border p-4 text-left transition-all duration-300 hover:scale-[1.03] hover:-translate-y-1 ${
        selected
          ? "border-white/30 bg-white/10 ring-2 ring-offset-2 ring-offset-[#060a12]"
          : "border-white/10 bg-black/30 hover:border-white/25"
      }`}
      style={{
        boxShadow: selected ? `0 0 32px ${subject.color}44, 0 0 0 2px ${subject.color}` : undefined,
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
        <p className="mt-3 text-lg font-black uppercase tracking-wide text-white">
          {subject.display_name}
        </p>
        <p className="text-[10px] font-semibold uppercase tracking-widest text-slate-500">
          {meta.rank}
        </p>
        <div className="mt-3 h-1.5 overflow-hidden rounded-full bg-slate-800">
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

export function SubjectRoadmapHub({
  initialData,
}: {
  initialData: MainTowerRoadmaps;
  courseCode: string;
}) {
  const [selected, setSelected] = useState<string>("dsa");

  const stats = useMemo(() => {
    const totalXp = initialData.subjects.reduce((s, sub) => s + xpFromSubject(sub), 0);
    const cleared = initialData.subjects.reduce(
      (s, sub) => s + sub.steps.filter((st) => st.status === "completed").length,
      0,
    );
    const level = Math.max(1, Math.floor(totalXp / 500) + 1);
    return { totalXp, cleared, level };
  }, [initialData.subjects]);

  const activeSubject = initialData.subjects.find((s) => s.subject_key === selected);

  return (
    <div className="space-y-6">
      {/* Game HUD */}
      <div className="flex flex-wrap items-stretch gap-3 rounded-2xl border border-cyan-500/20 bg-gradient-to-r from-slate-900/90 via-indigo-950/80 to-slate-900/90 p-4 shadow-lg shadow-cyan-500/5">
        <div className="flex min-w-[120px] flex-col justify-center rounded-xl border border-white/10 bg-black/30 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-cyan-400">Level</p>
          <p className="text-3xl font-black text-white">{stats.level}</p>
        </div>
        <div className="flex min-w-[140px] flex-col justify-center rounded-xl border border-white/10 bg-black/30 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-amber-400">Total XP</p>
          <p className="text-2xl font-black text-white">{stats.totalXp.toLocaleString()}</p>
        </div>
        <div className="flex min-w-[140px] flex-col justify-center rounded-xl border border-white/10 bg-black/30 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-emerald-400">
            Quests Cleared
          </p>
          <p className="text-2xl font-black text-white">{stats.cleared}</p>
        </div>
        <div className="flex flex-1 flex-col justify-center rounded-xl border border-white/10 bg-black/20 px-4 py-2">
          <p className="text-[10px] font-bold uppercase tracking-widest text-slate-400">
            Main Tower · {initialData.course_code}
          </p>
          <p className="text-sm text-slate-300">
            Select a skill track below. Clear quests to unlock placement boss fights on{" "}
            <span className="text-pink-400">Career</span>.
          </p>
        </div>
      </div>

      {/* Subject portals grid */}
      <div>
        <p className="mb-3 text-xs font-bold uppercase tracking-[0.3em] text-indigo-300">
          ◆ Choose Your Skill Track ◆
        </p>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6">
          {initialData.subjects.map((s) => (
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

      {/* Game menu actions */}
      <div className="flex flex-wrap gap-3 border-t border-white/10 pt-6">
        <Link
          href="/playground"
          className="rounded-xl border-2 border-cyan-500/50 bg-gradient-to-b from-cyan-600/80 to-cyan-800/80 px-5 py-2.5 text-sm font-black uppercase tracking-wide text-white shadow-lg shadow-cyan-500/20 transition hover:scale-105"
        >
          ⚔ Enter Training Ground
        </Link>
        <Link
          href="/career"
          className="rounded-xl border-2 border-pink-500/40 bg-gradient-to-b from-pink-600/70 to-purple-800/70 px-5 py-2.5 text-sm font-black uppercase tracking-wide text-white shadow-lg shadow-pink-500/15 transition hover:scale-105"
        >
          👑 Boss Fight · Career
        </Link>
        <Link
          href="/"
          className="rounded-xl border border-white/20 bg-black/40 px-5 py-2.5 text-sm font-semibold text-slate-300 transition hover:bg-white/5"
        >
          ← Exit to Campus
        </Link>
      </div>
    </div>
  );
}
