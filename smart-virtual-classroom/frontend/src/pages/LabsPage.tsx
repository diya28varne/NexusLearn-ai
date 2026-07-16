import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { ArrowLeft, Clock } from "lucide-react";
import { SortingLab } from "@/components/labs/SortingLab";
import { TreeLab } from "@/components/labs/TreeLab";
import { NetworkLab } from "@/components/labs/NetworkLab";
import { LogicLab } from "@/components/labs/LogicLab";
import { AITutor } from "@/components/tutor/AITutor";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { LAB_TYPES } from "@/lib/constants";
import { apiFetch } from "@/lib/api";
import { useAppStore } from "@/store/useAppStore";

const LAB_COMPONENTS: Record<string, React.ComponentType<{ onAskAI?: () => void }>> = {
  sorting: SortingLab,
  tree: TreeLab,
  network: NetworkLab,
  logic: LogicLab,
};

export function LabsPage() {
  const { labType } = useParams<{ labType: string }>();
  const navigate = useNavigate();
  const user = useAppStore((s) => s.user);
  const [showAI, setShowAI] = useState(false);
  const [seconds, setSeconds] = useState(0);
  const [sessionId, setSessionId] = useState<string | null>(null);

  const meta = LAB_TYPES.find((l) => l.id === labType);
  const LabComponent = labType ? LAB_COMPONENTS[labType] : null;

  useEffect(() => {
    if (!labType || !user) return;
    apiFetch<{ sessionId: string }>("/api/labs/session/start", {
      method: "POST",
      body: JSON.stringify({ studentId: user.id, labType, roomId: "default" }),
    })
      .then((res) => setSessionId(res.sessionId))
      .catch(() => {});

    return () => {
      if (sessionId) {
        apiFetch("/api/labs/session/end", {
          method: "POST",
          body: JSON.stringify({ sessionId, completionPercent: 100 }),
        }).catch(() => {});
      }
    };
  }, [labType, user]);

  useEffect(() => {
    const id = window.setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => clearInterval(id);
  }, []);

  if (!LabComponent || !meta) {
    return (
      <div className="p-6 text-center">
        <p>Lab not found</p>
        <Button className="mt-4" onClick={() => navigate("/labs")}>Back to Labs</Button>
      </div>
    );
  }

  return (
    <div className="grid gap-4 p-4 md:grid-cols-3 md:p-6">
      <div className={showAI ? "md:col-span-2" : "md:col-span-3"}>
        <div className="mb-4 flex items-center justify-between">
          <Button variant="ghost" size="sm" onClick={() => navigate("/labs")}>
            <ArrowLeft className="h-4 w-4" />
            Back
          </Button>
          <div className="flex items-center gap-2 text-sm text-text-sec">
            <Clock className="h-4 w-4" />
            {Math.floor(seconds / 60)}:{String(seconds % 60).padStart(2, "0")}
          </div>
        </div>

        <Card>
          <CardHeader>
            <CardTitle>
              {meta.icon} {meta.name}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <LabComponent onAskAI={() => setShowAI(true)} />
          </CardContent>
        </Card>
      </div>

      {showAI && (
        <div className="md:col-span-1">
          <AITutor compact labContext={meta.name} />
        </div>
      )}
    </div>
  );
}

export default LabsPage;
