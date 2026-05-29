"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { UrlInput } from "../components/url-input";
import { ProgressTracker } from "../components/progress-tracker";
import { submitTask } from "../lib/api-client";

export default function HomePage() {
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (url: string) => {
    setLoading(true);
    setError(null);
    try {
      const result = await submitTask(url);
      if (result.status === "cached" && result.document_id) {
        router.push(`/documents/${result.document_id}`);
        return;
      }
      setTaskId(result.task_id);
    } catch (err: any) {
      setError(err.message || "Failed to submit");
      setLoading(false);
    }
  };

  const handleComplete = (documentId: string) => {
    router.push(`/documents/${documentId}`);
  };

  const handleError = (err: string) => {
    setError(err);
    setLoading(false);
    setTaskId(null);
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-8">
      <h1 className="text-4xl font-bold mb-2">Video2MD</h1>
      <p className="text-gray-500 mb-8">Convert any video to structured Markdown</p>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 max-w-2xl w-full">
          {error}
        </div>
      )}

      {!taskId && (
        <UrlInput onSubmit={handleSubmit} loading={loading} />
      )}

      {taskId && (
        <ProgressTracker
          taskId={taskId}
          onComplete={handleComplete}
          onError={handleError}
        />
      )}
    </div>
  );
}
