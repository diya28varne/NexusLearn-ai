"use client";

interface CourseTabsProps {
  courses: string[];
  selected: string;
  onSelect: (code: string) => void;
}

export function CourseTabs({ courses, selected, onSelect }: CourseTabsProps) {
  return (
    <div className="flex flex-wrap gap-2">
      {courses.map((code) => (
        <button
          key={code}
          type="button"
          onClick={() => onSelect(code)}
          className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
            selected === code
              ? "bg-campus-accent text-white shadow-lg shadow-campus-accent/30"
              : "bg-campus-card text-slate-300 hover:bg-campus-card/80 hover:text-white"
          }`}
        >
          {code}
        </button>
      ))}
    </div>
  );
}
