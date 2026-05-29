"use client";

import { useEffect, useState } from "react";
import { streamProgress } from "../lib/api-client";

interface ProgressTrackerProps {
  taskId: string;
  onComplete: (documentId: string) => void;
  onError: (error: string) => void;
}

export function ProgressTracker({ taskId, onComplete, onError }: ProgressTrackerProps) {
  const [stage, setStage] = useState("");
  const [stageLabel, setStageLabel] = useState("Initializing...");
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const source = streamProgress(
      taskId,
      (event) => {
        if (event.stage_label) setStageLabel(event.stage_label);
        if (event.progress !== undefined) setProgress(event.progress);
        setStage(event.stage);

        if (event.stage === "done" && event.document_id) {
          onComplete(event.document_id);
        }
        if (event.stage === "error") {
          onError(event.error || "Processing failed");
        }
      },
      (err) => onError(err.message),
    );

    return () => source.close();
  }, [taskId, onComplete, onError]);

  return (
    <div className="w-full max-w-2xl space-y-4">
      <div className="text-center">
        <p className="text-lg font-medium text-gray-700">{stageLabel}</p>
        <p className="text-sm text-gray-500">{stage}</p>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-3">
        <div
          className="bg-blue-600 h-3 rounded-full transition-all duration-500"
          style={{ width: `${progress}%` }}
        />
      </div>
      <p className="text-center text-sm text-gray-500">{progress}%</p>
    </div>
  );
}
