import { useNavigate } from "react-router-dom";
import { LAB_TYPES } from "@/lib/constants";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";

export function Labs() {
  const navigate = useNavigate();

  return (
    <div className="space-y-6 p-4 md:p-6">
      <div>
        <h1 className="text-2xl font-bold">Interactive Labs</h1>
        <p className="text-text-sec">Hands-on simulations for core CS concepts</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {LAB_TYPES.map((lab) => (
          <Card
            key={lab.id}
            className="cursor-pointer transition-all duration-150 hover:border-purple/50 hover:glow-purple"
            onClick={() => navigate(`/labs/${lab.id}`)}
          >
            <CardHeader>
              <span className="text-3xl">{lab.icon}</span>
              <CardTitle className="text-base">{lab.name}</CardTitle>
              <CardDescription>{lab.description}</CardDescription>
            </CardHeader>
            <CardContent>
              <Button variant="secondary" size="sm" className="w-full">
                Open Lab
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}

export default Labs;
