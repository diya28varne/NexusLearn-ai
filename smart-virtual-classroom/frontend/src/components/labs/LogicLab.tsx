import { useCallback, useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";

type GateType = "AND" | "OR" | "NOT" | "XOR";

interface Gate {
  id: string;
  type: GateType;
  x: number;
  y: number;
  inputs: [boolean, boolean];
}

interface Wire {
  fromGate: string;
  fromPin: number;
  toGate: string;
  toPin: number;
}

function evalGate(type: GateType, a: boolean, b: boolean): boolean {
  switch (type) {
    case "AND": return a && b;
    case "OR": return a || b;
    case "NOT": return !a;
    case "XOR": return a !== b;
    default: return false;
  }
}

interface LogicLabProps {
  onAskAI?: () => void;
}

export function LogicLab({ onAskAI }: LogicLabProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [gates, setGates] = useState<Gate[]>([
    { id: "g1", type: "AND", x: 200, y: 120, inputs: [true, false] },
    { id: "g2", type: "OR", x: 200, y: 220, inputs: [false, true] },
  ]);
  const [wires] = useState<Wire[]>([]);
  const [inputA, setInputA] = useState(true);
  const [inputB, setInputB] = useState(false);
  const [truthTable, setTruthTable] = useState<string[][] | null>(null);
  const [placing, setPlacing] = useState<GateType | null>(null);

  const outputs = gates.map((g) => {
    const a = g.type === "NOT" ? inputA : g.inputs[0] ?? inputA;
    const b = g.inputs[1] ?? inputB;
    return evalGate(g.type, a, b);
  });

  const draw = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    ctx.fillStyle = "#050510";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    // Input switches
    ctx.fillStyle = inputA ? "#1D9E75" : "#2a2850";
    ctx.fillRect(30, 100, 40, 24);
    ctx.fillStyle = inputB ? "#1D9E75" : "#2a2850";
    ctx.fillRect(30, 200, 40, 24);
    ctx.fillStyle = "#e0dff8";
    ctx.font = "12px Inter";
    ctx.fillText("A", 45, 95);
    ctx.fillText("B", 45, 195);

    wires.forEach((w) => {
      const from = gates.find((g) => g.id === w.fromGate);
      const to = gates.find((g) => g.id === w.toGate);
      if (!from || !to) return;
      const outVal = evalGate(from.type, from.inputs[0], from.inputs[1]);
      ctx.strokeStyle = outVal ? "#1D9E75" : "#2a2850";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(from.x + 50, from.y);
      ctx.lineTo(to.x - 10, to.y);
      ctx.stroke();
    });

    gates.forEach((g, i) => {
      ctx.fillStyle = "#1e1e3a";
      ctx.strokeStyle = "#534AB7";
      ctx.lineWidth = 2;
      ctx.fillRect(g.x - 10, g.y - 20, 60, 40);
      ctx.strokeRect(g.x - 10, g.y - 20, 60, 40);
      ctx.fillStyle = "#e0dff8";
      ctx.font = "11px JetBrains Mono";
      ctx.fillText(g.type, g.x, g.y + 4);

      const out = outputs[i];
      ctx.beginPath();
      ctx.arc(g.x + 55, g.y, 6, 0, Math.PI * 2);
      ctx.fillStyle = out ? "#1D9E75" : "#2a2850";
      ctx.fill();
    });
  }, [gates, wires, inputA, inputB, outputs]);

  useEffect(() => {
    draw();
  }, [draw]);

  const addGate = (type: GateType) => setPlacing(type);

  const handleCanvasClick = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!placing) return;
    const rect = canvasRef.current!.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    setGates((prev) => [
      ...prev,
      { id: crypto.randomUUID(), type: placing, x, y, inputs: [inputA, inputB] },
    ]);
    setPlacing(null);
  };

  const exportTruthTable = () => {
    const gate = gates[0];
    if (!gate) return;
    const rows: string[][] = [["A", "B", "Out"]];
    for (let a = 0; a <= 1; a++) {
      for (let b = 0; b <= 1; b++) {
        const out = evalGate(gate.type, !!a, !!b);
        rows.push([String(a), String(b), out ? "1" : "0"]);
      }
    }
    setTruthTable(rows);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        {(["AND", "OR", "NOT", "XOR"] as GateType[]).map((t) => (
          <Button key={t} size="sm" variant={placing === t ? "default" : "secondary"} onClick={() => addGate(t)}>
            {t}
          </Button>
        ))}
        <Button size="sm" variant="ghost" onClick={() => setInputA(!inputA)}>Toggle A ({inputA ? 1 : 0})</Button>
        <Button size="sm" variant="ghost" onClick={() => setInputB(!inputB)}>Toggle B ({inputB ? 1 : 0})</Button>
        <Button size="sm" variant="outline" onClick={exportTruthTable}>Export Truth Table</Button>
        {onAskAI && <Button size="sm" variant="outline" onClick={onAskAI}>Ask AI</Button>}
      </div>
      {placing && <p className="text-xs text-amber">Click canvas to place {placing} gate</p>}
      <canvas
        ref={canvasRef}
        width={640}
        height={360}
        className="w-full rounded-xl border border-border"
        onClick={handleCanvasClick}
      />
      {truthTable && (
        <table className="w-full max-w-xs rounded-lg border border-border text-sm">
          <tbody>
            {truthTable.map((row, i) => (
              <tr key={i} className={i === 0 ? "bg-bg-raised font-semibold" : ""}>
                {row.map((cell, j) => (
                  <td key={j} className="border border-border px-3 py-1 text-center">{cell}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}

export default LogicLab;
