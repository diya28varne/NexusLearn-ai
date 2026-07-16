import { useCallback, useEffect, useRef, useState } from "react";
import { useParams } from "react-router-dom";
import { Hand, Eraser, Pin, Send, Circle } from "lucide-react";
import { useAppStore } from "@/store/useAppStore";
import { useWebSocket } from "@/hooks/useWebSocket";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import { uid } from "@/lib/utils";
import type { ClassroomQuestion, Participant, WhiteboardStroke } from "@/types";

const COLORS = ["#534AB7", "#1D9E75", "#EF9F27", "#D85A30", "#e0dff8"];

export function Classroom() {
  const { roomId = "main" } = useParams();
  const user = useAppStore((s) => s.user);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const drawingRef = useRef(false);
  const currentStroke = useRef<WhiteboardStroke | null>(null);

  const [color, setColor] = useState(COLORS[0]);
  const [lineWidth, setLineWidth] = useState(3);
  const [eraser, setEraser] = useState(false);
  const [strokes, setStrokes] = useState<WhiteboardStroke[]>([]);
  const [questions, setQuestions] = useState<ClassroomQuestion[]>([]);
  const [questionInput, setQuestionInput] = useState("");
  const [handRaised, setHandRaised] = useState(false);

  const { connected, participants, sendStroke, sendQuestion, raiseHand } = useWebSocket({
    roomId,
    studentId: user?.id ?? "guest",
    studentName: user?.name,
    onStroke: (stroke) => setStrokes((prev) => [...prev, stroke]),
    onQuestion: (q) => setQuestions((prev) => [...prev, q]),
    enabled: !!user,
  });

  const redraw = useCallback(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.fillStyle = "#0d0d1f";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    strokes.forEach((s) => {
      if (s.points.length < 2) return;
      ctx.strokeStyle = s.color;
      ctx.lineWidth = s.width;
      ctx.lineCap = "round";
      ctx.lineJoin = "round";
      ctx.beginPath();
      ctx.moveTo(s.points[0].x, s.points[0].y);
      s.points.slice(1).forEach((p) => ctx.lineTo(p.x, p.y));
      ctx.stroke();
    });
  }, [strokes]);

  useEffect(() => {
    redraw();
  }, [redraw]);

  const getPos = (e: React.MouseEvent<HTMLCanvasElement>) => {
    const rect = canvasRef.current!.getBoundingClientRect();
    const scaleX = canvasRef.current!.width / rect.width;
    const scaleY = canvasRef.current!.height / rect.height;
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY,
    };
  };

  const startDraw = (e: React.MouseEvent<HTMLCanvasElement>) => {
    drawingRef.current = true;
    const pos = getPos(e);
    currentStroke.current = {
      id: uid(),
      points: [pos],
      color: eraser ? "#0d0d1f" : color,
      width: eraser ? lineWidth * 3 : lineWidth,
      userId: user?.id ?? "guest",
    };
  };

  const draw = (e: React.MouseEvent<HTMLCanvasElement>) => {
    if (!drawingRef.current || !currentStroke.current) return;
    const pos = getPos(e);
    currentStroke.current.points.push(pos);
    redraw();
    const ctx = canvasRef.current?.getContext("2d");
    if (ctx && currentStroke.current.points.length >= 2) {
      const pts = currentStroke.current.points;
      const last = pts[pts.length - 2];
      ctx.strokeStyle = currentStroke.current.color;
      ctx.lineWidth = currentStroke.current.width;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(last.x, last.y);
      ctx.lineTo(pos.x, pos.y);
      ctx.stroke();
    }
  };

  const endDraw = () => {
    if (currentStroke.current) {
      setStrokes((prev) => [...prev, currentStroke.current!]);
      sendStroke(currentStroke.current);
    }
    drawingRef.current = false;
    currentStroke.current = null;
  };

  const handleQuestion = () => {
    if (!questionInput.trim()) return;
    sendQuestion(questionInput.trim());
    setQuestions((prev) => [
      ...prev,
      {
        id: uid(),
        author: user?.name ?? "You",
        text: questionInput.trim(),
        pinned: false,
        timestamp: new Date().toISOString(),
      },
    ]);
    setQuestionInput("");
  };

  const toggleHand = () => {
    const next = !handRaised;
    setHandRaised(next);
    raiseHand(next);
  };

  const togglePin = (id: string) => {
    setQuestions((prev) =>
      prev.map((q) => (q.id === id ? { ...q, pinned: !q.pinned } : q)),
    );
  };

  return (
    <div className="flex h-[calc(100vh-3rem)] flex-col gap-4 p-4 lg:flex-row">
      <div className="flex min-h-0 flex-1 flex-col gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <span className={cn("flex items-center gap-1 text-sm", connected ? "text-teal" : "text-coral")}>
            <Circle className="h-2 w-2 fill-current" />
            {connected ? "Live" : "Connecting…"}
          </span>
          <span className="text-sm text-text-sec">Room: {roomId}</span>
          <div className="flex gap-1">
            {COLORS.map((c) => (
              <button
                key={c}
                type="button"
                className={cn("h-6 w-6 rounded-full border-2", color === c ? "border-white" : "border-transparent")}
                style={{ backgroundColor: c }}
                onClick={() => { setColor(c); setEraser(false); }}
              />
            ))}
          </div>
          <input
            type="range"
            min={1}
            max={12}
            value={lineWidth}
            onChange={(e) => setLineWidth(+e.target.value)}
            className="w-20"
          />
          <Button size="sm" variant={eraser ? "default" : "ghost"} onClick={() => setEraser(!eraser)}>
            <Eraser className="h-4 w-4" />
          </Button>
          <Button size="sm" variant={handRaised ? "teal" : "secondary"} onClick={toggleHand}>
            <Hand className="h-4 w-4" />
            Raise Hand
          </Button>
        </div>

        <canvas
          ref={canvasRef}
          width={900}
          height={500}
          className="w-full flex-1 cursor-crosshair rounded-xl border border-border bg-bg-surface"
          onMouseDown={startDraw}
          onMouseMove={draw}
          onMouseUp={endDraw}
          onMouseLeave={endDraw}
        />

        <div className="flex gap-2">
          <Input
            placeholder="Ask a question…"
            value={questionInput}
            onChange={(e) => setQuestionInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleQuestion()}
            className="flex-1"
          />
          <Button onClick={handleQuestion}>
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </div>

      <div className="flex w-full flex-col gap-4 lg:w-72">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Participants ({participants.length})</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2">
            {(participants.length ? participants : [{ id: user?.id ?? "1", name: user?.name ?? "You", status: "active" as const, handRaised }]).map(
              (p: Participant) => (
                <div key={p.id} className="flex items-center gap-2 text-sm">
                  <div className="flex h-8 w-8 items-center justify-center rounded-full bg-purple/30 text-xs font-semibold">
                    {p.name.slice(0, 2).toUpperCase()}
                  </div>
                  <span className="flex-1">{p.name}</span>
                  <Circle
                    className={cn(
                      "h-2 w-2 fill-current",
                      p.status === "active" ? "text-teal" : "text-text-muted",
                    )}
                  />
                  {p.handRaised && <Hand className="h-3 w-3 text-amber" />}
                </div>
              ),
            )}
          </CardContent>
        </Card>

        <Card className="min-h-0 flex-1 overflow-hidden">
          <CardHeader className="pb-2">
            <CardTitle className="text-sm">Q&amp;A Feed</CardTitle>
          </CardHeader>
          <CardContent className="max-h-64 space-y-2 overflow-y-auto">
            {questions.length === 0 && (
              <p className="text-sm text-text-muted">No questions yet</p>
            )}
            {questions.map((q) => (
              <div
                key={q.id}
                className={cn(
                  "rounded-lg border p-2 text-sm",
                  q.pinned ? "border-amber bg-amber/10" : "border-border bg-bg-raised",
                )}
              >
                <div className="flex items-start justify-between gap-2">
                  <span className="font-medium text-purple-lt">{q.author}</span>
                  <button type="button" onClick={() => togglePin(q.id)}>
                    <Pin className={cn("h-3 w-3", q.pinned ? "text-amber" : "text-text-muted")} />
                  </button>
                </div>
                <p className="mt-1 text-text-sec">{q.text}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default Classroom;
