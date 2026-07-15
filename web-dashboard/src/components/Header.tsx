import Link from "next/link";

const links = [
  { href: "/", label: "Dashboard" },
  { href: "/twin", label: "Digital Twin" },
  { href: "/library", label: "AI Library" },
  { href: "/playground", label: "Playground" },
  { href: "/career", label: "Career" },
  { href: "/analytics", label: "AI Analytics" },
  { href: "/progress", label: "My Progress" },
];

export function Header({ userName }: { userName?: string }) {
  return (
    <header className="border-b border-white/10 bg-campus-panel/80 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
        <div>
          <p className="text-xs uppercase tracking-widest text-campus-accent">
            NexusLearn AI
          </p>
          <h1 className="text-xl font-semibold text-white">
            Adaptive Virtual University
          </h1>
        </div>
        <nav className="flex items-center gap-6">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className="text-sm text-slate-300 transition hover:text-white"
            >
              {link.label}
            </Link>
          ))}
          {userName && (
            <span className="rounded-full bg-campus-card px-3 py-1 text-xs text-slate-300">
              {userName}
            </span>
          )}
        </nav>
      </div>
    </header>
  );
}
