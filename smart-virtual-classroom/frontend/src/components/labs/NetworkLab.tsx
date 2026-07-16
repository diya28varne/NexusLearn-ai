import { useCallback, useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";

type NodeType = "pc" | "switch" | "router" | "server";

interface NetNode {
  id: string;
  type: NodeType;
  x: number;
  y: number;
  label: string;
}

interface Edge {
  from: string;
  to: string;
}

const COLORS: Record<NodeType, string> = {
  pc: "#534AB7",
  switch: "#1D9E75",
  router: "#EF9F27",
  server: "#D85A30",
};

const INITIAL_NODES: NetNode[] = [
  { id: "pc1", type: "pc", x: 80, y: 200, label: "PC1" },
  { id: "sw1", type: "switch", x: 220, y: 200, label: "Switch" },
  { id: "rt1", type: "router", x: 380, y: 200, label: "Router" },
  { id: "srv1", type: "server", x: 540, y: 200, label: "Server" },
];

interface NetworkLabProps {
  onAskAI?: () => void;
}

export function NetworkLab({ onAskAI }: NetworkLabProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [nodes, setNodes] = useState<NetNode[]>(INITIAL_NODES);
  const [edges, setEdges] = useState<Edge[]>([
    { from: "pc1", to: "sw1" },
    { from: "sw1", to: "rt1" },
    { from: "rt1", to: "srv1" },
  ]);
  const [selected, setSelected] = useState<string | null>(null);
  const [packet, setPacket] = useState<{ t: number; path: NetNode[] } | null>(null);
  const [log, setLog] = useState<string[]>([]);
  const [pingMs, setPingMs] = useState<number | null>(null);
  const dragRef = useRef<{ id: string; ox: number; oy: number } | null>(null);

  const draw = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    ctx.fillStyle = "#050510";
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    edges.forEach(({ from, to }) => {
      const a = nodes.find((n) => n.id === from);
      const b = nodes.find((n) => n.id === to);
      if (!a || !b) return;
      ctx.strokeStyle = "#2a2850";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(a.x, a.y);
      ctx.lineTo(b.x, b.y);
      ctx.stroke();
    });

    nodes.forEach((n) => {
      ctx.beginPath();
      ctx.arc(n.x, n.y, 28, 0, Math.PI * 2);
      ctx.fillStyle = COLORS[n.type];
      ctx.fill();
      ctx.strokeStyle = selected === n.id ? "#9990e8" : "#e0dff8";
      ctx.lineWidth = selected === n.id ? 3 : 1;
      ctx.stroke();
      ctx.fillStyle = "#e0dff8";
      ctx.font = "12px Inter, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(n.label, n.x, n.y + 45);
    });

    if (packet) {
      const idx = Math.floor(packet.t * (packet.path.length - 1));
      const frac = packet.t * (packet.path.length - 1) - idx;
      const a = packet.path[idx];
      const b = packet.path[Math.min(idx + 1, packet.path.length - 1)];
      const px = a.x + (b.x - a.x) * frac;
      const py = a.y + (b.y - a.y) * frac;
      ctx.beginPath();
      ctx.arc(px, py, 8, 0, Math.PI * 2);
      ctx.fillStyle = "#9990e8";
      ctx.shadowColor = "#534AB7";
      ctx.shadowBlur = 15;
      ctx.fill();
      ctx.shadowBlur = 0;
    }
  }, [nodes, edges, selected, packet]);

  useEffect(() => {
    draw();
  }, [draw]);

  useEffect(() => {
    if (!packet) return;
    let start = performance.now();
    const duration = 3000;
    let frame: number;
    const animate = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      setPacket((p) => (p ? { ...p, t } : null));
      if (t < 1) frame = requestAnimationFrame(animate);
      else setPacket(null);
    };
    frame = requestAnimationFrame(animate);
    return () => cancelAnimationFrame(frame);
  }, [packet?.path]);

  const getCanvasPos = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = canvasRef.current!.getBoundingClientRect();
    return { x: e.clientX - rect.left, y: e.clientY - rect.top };
  };

  const handleMouseDown = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const { x, y } = getCanvasPos(e);
    const hit = nodes.find((n) => Math.hypot(n.x - x, n.y - y) < 28);
    if (hit) {
      if (selected && selected !== hit.id) {
        setEdges((prev) => [...prev, { from: selected, to: hit.id }]);
        setSelected(null);
      } else {
        setSelected(hit.id);
        dragRef.current = { id: hit.id, ox: x - hit.x, oy: y - hit.y };
      }
    }
  };

  const handleMouseMove = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!dragRef.current) return;
    const { x, y } = getCanvasPos(e);
    setNodes((prev) =>
      prev.map((n) =>
        n.id === dragRef.current!.id
          ? { ...n, x: x - dragRef.current!.ox, y: y - dragRef.current!.oy }
          : n,
      ),
    );
  };

  const handleMouseUp = () => {
    dragRef.current = null;
  };

  const sendPacket = () => {
    const path = ["pc1", "sw1", "rt1", "srv1"]
      .map((id) => nodes.find((n) => n.id === id))
      .filter(Boolean) as NetNode[];
    setPacket({ t: 0, path });
    setLog([path.map((n) => n.label).join(" → ")]);
    setPingMs(Math.floor(Math.random() * 30) + 12);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap gap-2">
        <Button size="sm" onClick={sendPacket}>Send Packet</Button>
        <Button size="sm" variant="secondary" onClick={() => setSelected(null)}>Cancel Link</Button>
        {onAskAI && <Button size="sm" variant="outline" onClick={onAskAI}>Ask AI</Button>}
        {pingMs !== null && <span className="self-center text-sm text-teal">Ping: {pingMs}ms</span>}
      </div>
      <p className="text-xs text-text-muted">Click two nodes to connect • Drag to reposition</p>
      <canvas
        ref={canvasRef}
        width={640}
        height={360}
        className="w-full cursor-crosshair rounded-xl border border-border"
        onMouseDown={handleMouseDown}
        onMouseMove={handleMouseMove}
        onMouseUp={handleMouseUp}
        onMouseLeave={handleMouseUp}
      />
      {log.length > 0 && (
        <div className="rounded-lg border border-border bg-bg-raised p-3 font-mono text-sm text-text-sec">
          {log.map((l) => (
            <div key={l}>Packet journey: {l}</div>
          ))}
        </div>
      )}
    </div>
  );
}

export default NetworkLab;
