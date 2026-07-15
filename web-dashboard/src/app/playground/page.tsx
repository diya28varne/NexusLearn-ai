import { Header } from "@/components/Header";
import { PlaygroundClient } from "@/components/playground/PlaygroundClient";

export default function PlaygroundPage() {
  return (
    <>
      <Header />
      <main className="mx-auto max-w-7xl px-6 py-8">
        <h2 className="text-2xl font-semibold text-white">Coding Playground</h2>
        <p className="mt-1 text-sm text-slate-400">
          Write, run, and get AI code review — updates your Digital Twin coding ability
        </p>
        <div className="mt-8">
          <PlaygroundClient courseCode="CS301" />
        </div>
      </main>
    </>
  );
}
