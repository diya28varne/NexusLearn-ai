export type RoadmapStepStatus = "locked" | "available" | "in_progress" | "completed";

export interface RoadmapStep {
  step_key: string;
  title: string;
  estimated_hours: number;
  topic_tag: string;
  status: RoadmapStepStatus;
  mastery: number;
}

export interface SubjectRoadmap {
  subject_key: string;
  display_name: string;
  description: string;
  color: string;
  progress_percent: number;
  steps: RoadmapStep[];
  recommended_next: string | null;
}

export interface MainTowerRoadmaps {
  course_code: string;
  hub_scene: string;
  subjects: SubjectRoadmap[];
}

export interface TowerFloor {
  id: string;
  level: number;
  name: string;
  tagline: string;
  icon: string;
  accent: string;
  subjects: string[];
  rooms: { name: string; status: string; online: number }[];
  totalOnline: number;
}
