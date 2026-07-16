import {
  Radar,
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  ResponsiveContainer,
  Legend,
} from "recharts";
import type { SkillScores } from "@/types";

interface SkillRadarProps {
  student: SkillScores;
  average?: SkillScores;
}

const KEYS: (keyof SkillScores)[] = ["dsa", "algorithms", "oop", "networks", "os", "dbms"];
const LABELS: Record<keyof SkillScores, string> = {
  dsa: "DSA",
  algorithms: "Algorithms",
  oop: "OOP",
  networks: "Networks",
  os: "OS",
  dbms: "DBMS",
};

export function SkillRadar({ student, average }: SkillRadarProps) {
  const data = KEYS.map((key) => ({
    subject: LABELS[key],
    student: student[key],
    average: average?.[key] ?? 0,
  }));

  return (
    <ResponsiveContainer width="100%" height={280}>
      <RadarChart data={data}>
        <PolarGrid stroke="#2a2850" />
        <PolarAngleAxis dataKey="subject" tick={{ fill: "#8884b0", fontSize: 11 }} />
        <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: "#4a4870", fontSize: 10 }} />
        <Radar name="You" dataKey="student" stroke="#534AB7" fill="#534AB7" fillOpacity={0.35} />
        {average && (
          <Radar name="Class Avg" dataKey="average" stroke="#1D9E75" fill="#1D9E75" fillOpacity={0.15} />
        )}
        <Legend />
      </RadarChart>
    </ResponsiveContainer>
  );
}

export default SkillRadar;
