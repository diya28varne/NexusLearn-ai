export interface LibraryDocument {
  id: string;
  course_code: string;
  title: string;
  filename: string;
  content_type: string;
  chunk_count: number;
  status: string;
  uploaded_at: string;
}

export interface LibrarySearchHit {
  document_id: string;
  document_title: string;
  chunk_text: string;
  score: number;
}

export interface LibrarySummary {
  document_id: string;
  title: string;
  summary: string;
  key_points: string[];
}

export interface Flashcard {
  front: string;
  back: string;
}

export interface KnowledgeGraphNode {
  node_key: string;
  title: string;
  activity_type: string;
  mastery: number;
  status: string;
  prerequisites: string[];
}

export interface KnowledgeGraph {
  course_code: string;
  nodes: KnowledgeGraphNode[];
  edges: { source: string; target: string }[];
}
