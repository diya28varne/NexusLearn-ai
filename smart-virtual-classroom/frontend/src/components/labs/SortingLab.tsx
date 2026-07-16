import { useCallback, useEffect, useRef, useState } from "react";
import { Play, Pause, RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

type SortAlgo = "bubble" | "merge" | "quick";

interface SortStep {
  array: number[];
  comparing: [number, number] | null;
  sorted: number[];
  pivot?: number;
}

function generateArray(size = 30): number[] {
  return Array.from({ length: size }, () => Math.floor(Math.random() * 90) + 10);
}

function* bubbleSort(arr: number[]): Generator<SortStep> {
  const a = [...arr];
  const sorted: number[] = [];
  for (let i = 0; i < a.length; i++) {
    for (let j = 0; j < a.length - i - 1; j++) {
      yield { array: [...a], comparing: [j, j + 1], sorted: [...sorted] };
      if (a[j] > a[j + 1]) {
        [a[j], a[j + 1]] = [a[j + 1], a[j]];
        yield { array: [...a], comparing: [j, j + 1], sorted: [...sorted] };
      }
    }
    sorted.push(a.length - i - 1);
  }
  yield { array: [...a], comparing: null, sorted: a.map((_, i) => i) };
}

function* mergeSortGen(arr: number[]): Generator<SortStep> {
  const steps: SortStep[] = [];
  function merge(left: number[], right: number[], base: number[]): number[] {
    const result: number[] = [];
    let li = 0;
    let ri = 0;
    while (li < left.length && ri < right.length) {
      steps.push({ array: [...base], comparing: null, sorted: [] });
      if (left[li] <= right[ri]) result.push(left[li++]);
      else result.push(right[ri++]);
    }
    return result.concat(left.slice(li)).concat(right.slice(ri));
  }
  function sort(a: number[]): number[] {
    if (a.length <= 1) return a;
    const mid = Math.floor(a.length / 2);
    const left = sort(a.slice(0, mid));
    const right = sort(a.slice(mid));
    const merged = merge(left, right, a);
    steps.push({ array: merged, comparing: null, sorted: merged.map((_, i) => i) });
    return merged;
  }
  sort([...arr]);
  for (const s of steps) yield s;
  yield { array: sort([...arr]), comparing: null, sorted: arr.map((_, i) => i) };
}

function* quickSortGen(arr: number[]): Generator<SortStep> {
  const a = [...arr];
  const stack: [number, number][] = [[0, a.length - 1]];
  while (stack.length) {
    const [low, high] = stack.pop()!;
    if (low >= high) continue;
    const pivot = a[high];
    let i = low;
    for (let j = low; j < high; j++) {
      yield { array: [...a], comparing: [j, high], sorted: [], pivot: high };
      if (a[j] < pivot) {
        if (i !== j) [a[i], a[j]] = [a[j], a[i]];
        i++;
        yield { array: [...a], comparing: [i - 1, j], sorted: [], pivot: high };
      }
    }
    [a[i], a[high]] = [a[high], a[i]];
    stack.push([low, i - 1], [i + 1, high]);
  }
  yield { array: [...a], comparing: null, sorted: a.map((_, idx) => idx) };
}

interface SortingLabProps {
  onAskAI?: () => void;
}

export function SortingLab({ onAskAI }: SortingLabProps) {
  const [array, setArray] = useState(generateArray);
  const [steps, setSteps] = useState<SortStep[]>([]);
  const [stepIdx, setStepIdx] = useState(0);
  const [running, setRunning] = useState(false);
  const [speed, setSpeed] = useState(5);
  const [comparisons, setComparisons] = useState(0);
  const [elapsed, setElapsed] = useState(0);
  const timerRef = useRef<number | null>(null);
  const startTimeRef = useRef(0);

  const current = steps[stepIdx] ?? { array, comparing: null, sorted: [] };

  const runSort = useCallback((algo: SortAlgo) => {
    const gen =
      algo === "bubble" ? bubbleSort(array) : algo === "merge" ? mergeSortGen(array) : quickSortGen(array);
    const allSteps = [...gen];
    setSteps(allSteps);
    setStepIdx(0);
    setComparisons(allSteps.filter((s) => s.comparing).length);
    setRunning(true);
    startTimeRef.current = Date.now();
  }, [array]);

  useEffect(() => {
    if (!running || steps.length === 0) return;
    const delay = Math.max(10, 100 - speed * 9);
    const id = window.setTimeout(() => {
      if (stepIdx < steps.length - 1) {
        setStepIdx((i) => i + 1);
        setElapsed(Date.now() - startTimeRef.current);
      } else {
        setRunning(false);
      }
    }, delay);
    return () => clearTimeout(id);
  }, [running, stepIdx, steps, speed]);

  useEffect(() => {
    if (running) {
      timerRef.current = window.setInterval(() => {
        setElapsed(Date.now() - startTimeRef.current);
      }, 100);
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [running]);

  const reset = () => {
    setRunning(false);
    setSteps([]);
    setStepIdx(0);
    setArray(generateArray());
    setComparisons(0);
    setElapsed(0);
  };

  const displayArray = current.array.length ? current.array : array;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2">
        <Button size="sm" onClick={() => runSort("bubble")} disabled={running}>Bubble Sort</Button>
        <Button size="sm" variant="secondary" onClick={() => runSort("merge")} disabled={running}>Merge Sort</Button>
        <Button size="sm" variant="secondary" onClick={() => runSort("quick")} disabled={running}>Quick Sort</Button>
        <Button size="sm" variant="ghost" onClick={() => setRunning(!running)} disabled={!steps.length}>
          {running ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
        </Button>
        <Button size="sm" variant="ghost" onClick={reset}><RotateCcw className="h-4 w-4" /></Button>
        {onAskAI && (
          <Button size="sm" variant="outline" onClick={onAskAI}>Ask AI about this</Button>
        )}
      </div>

      <div className="flex items-center gap-4 text-sm text-text-sec">
        <label className="flex items-center gap-2">
          Speed: {speed}x
          <input type="range" min={1} max={10} value={speed} onChange={(e) => setSpeed(+e.target.value)} className="w-24" />
        </label>
        <span>Comparisons: {comparisons}</span>
        <span>Time: {(elapsed / 1000).toFixed(1)}s</span>
      </div>

      <div className="flex h-64 items-end justify-center gap-1 rounded-xl border border-border bg-bg-deep p-4">
        {displayArray.map((val, i) => {
          const isComparing = current.comparing?.includes(i);
          const isSorted = current.sorted.includes(i);
          const isPivot = current.pivot === i;
          return (
            <div
              key={`${i}-${val}`}
              className={cn(
                "w-full max-w-[20px] rounded-t transition-all duration-75",
                isPivot && "bg-purple",
                isComparing && !isPivot && "bg-amber",
                isSorted && !isComparing && "bg-teal",
                !isComparing && !isSorted && !isPivot && "bg-purple/40",
              )}
              style={{ height: `${val * 2.2}px` }}
            />
          );
        })}
      </div>
    </div>
  );
}

export default SortingLab;
