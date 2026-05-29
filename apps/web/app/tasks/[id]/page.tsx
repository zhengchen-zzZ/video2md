"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ProgressTracker } from "../../../components/progress-tracker";

export default function TaskProgressPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-8">
      <h1 className="text-2xl font-bold mb-8">Processing Video</h1>

      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700 max-w-2xl w-full">
          {error}
        </div>
      )}

      <ProgressTracker
        taskId={params.id}
        onComplete={(docId) => router.push(`/documents/${docId}`)}
        onError={(err) => setError(err)}
      />
    </div>
  );
}
