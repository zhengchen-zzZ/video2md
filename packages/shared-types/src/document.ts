import type { Video } from "./video";

export interface KeyPoint {
  point: string;
  detail: string;
}

export interface TimelineEntry {
  timestamp: number;
  title: string;
  detail: string;
}

export interface Concept {
  term: string;
  explanation: string;
}

export interface ActionItem {
  action: string;
  priority: "high" | "medium" | "low";
}

export interface Document {
  id: string;
  video: Video;
  title: string;
  summary: string;
  key_points: KeyPoint[];
  timeline: TimelineEntry[];
  concepts: Concept[];
  action_items: ActionItem[];
  markdown_raw: string;
  language: string;
  model_used: string;
  created_at: string;
  updated_at: string;
}

export interface DocumentListItem {
  id: string;
  title: string;
  video: Pick<Video, "platform" | "thumbnail_url">;
  language: string;
  created_at: string;
}

export interface DocumentListResponse {
  items: DocumentListItem[];
  total: number;
  page: number;
  per_page: number;
}

export interface DocumentUpdateRequest {
  summary?: string;
  key_points?: KeyPoint[];
  timeline?: TimelineEntry[];
  concepts?: Concept[];
  action_items?: ActionItem[];
}
