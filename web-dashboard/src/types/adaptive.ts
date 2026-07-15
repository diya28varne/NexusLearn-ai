export interface AdaptiveRecommendation {
  activity_type: string;
  resource_id: string;
  title: string;
  reason: string;
  priority: "critical" | "recommended" | "optional";
  estimated_minutes: number;
  delivery_mode: "vr" | "web" | "either";
  scene_id?: string;
  node_key: string;
}

export interface AdaptiveNextResponse {
  course_code: string;
  learning_style: string;
  primary: AdaptiveRecommendation;
  alternates: AdaptiveRecommendation[];
}
