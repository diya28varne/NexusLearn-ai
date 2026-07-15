export type RoadmapStepStatus = "locked" | "available" | "in_progress" | "completed";

export type RoadmapStep = {
  step_key: string;
  title: string;
  estimated_hours: number;
  topic_tag: string;
  status: RoadmapStepStatus;
  mastery: number;
};

export type SubjectRoadmap = {
  subject_key: string;
  display_name: string;
  description: string;
  color: string;
  progress_percent: number;
  steps: RoadmapStep[];
  recommended_next: string | null;
};

export type MainTowerRoadmaps = {
  course_code: string;
  hub_scene: string;
  subjects: SubjectRoadmap[];
};
