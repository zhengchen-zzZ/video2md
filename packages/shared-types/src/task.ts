export type TaskStatus =
  | "pending"
  | "fetching"
  | "transcribing"
  | "processing"
  | "generating"
  | "completed"
  | "failed";

export interface TaskCreateRequest {
  url: string;
}

export interface TaskSubmitResponse {
  status: "cached" | "queued" | "processing";
  task_id: string;
  document_id?: string;
}

export interface ProgressEvent {
  stage: TaskStatus | "done" | "error";
  stage_label?: string;
  progress?: number;
  task_id?: string;
  document_id?: string;
  error?: string;
  error_code?: string;
}

export interface TaskInfo {
  id: string;
  video_id: string;
  status: TaskStatus;
  progress: number;
  stage_label: string;
  error_message?: string;
  created_at: string;
  completed_at?: string;
}
