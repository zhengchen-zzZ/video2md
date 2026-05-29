export type Platform = "youtube" | "bilibili";

export interface Video {
  id: string;
  platform: Platform;
  video_id: string;
  url: string;
  title: string;
  duration: number;
  language: string;
  thumbnail_url: string;
  created_at: string;
}
