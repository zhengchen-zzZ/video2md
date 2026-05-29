"use client";

import { useState } from "react";

interface MarkdownEditorProps {
  document: any;
  onSave: (data: any) => Promise<void>;
}

export function MarkdownEditor({ document, onSave }: MarkdownEditorProps) {
  const [summary, setSummary] = useState(document.summary || "");
  const [keyPoints, setKeyPoints] = useState(document.key_points || []);
  const [timeline, setTimeline] = useState(document.timeline || []);
  const [concepts, setConcepts] = useState(document.concepts || []);
  const [actionItems, setActionItems] = useState(document.action_items || []);
  const [saving, setSaving] = useState(false);

  const handleSave = async () => {
    setSaving(true);
    try {
      await onSave({ summary, key_points: keyPoints, timeline, concepts, action_items: actionItems });
    } finally {
      setSaving(false);
    }
  };

  const updateKeyPoint = (index: number, field: string, value: string) => {
    const updated = [...keyPoints];
    updated[index] = { ...updated[index], [field]: value };
    setKeyPoints(updated);
  };

  const addKeyPoint = () => {
    setKeyPoints([...keyPoints, { point: "", detail: "" }]);
  };

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <label className="block font-medium mb-1">Summary</label>
        <textarea
          value={summary}
          onChange={(e) => setSummary(e.target.value)}
          className="w-full p-3 border rounded-lg"
          rows={4}
        />
      </div>

      <div>
        <label className="block font-medium mb-1">Key Points</label>
        {keyPoints.map((kp: any, i: number) => (
          <div key={i} className="flex gap-2 mb-2">
            <input
              value={kp.point}
              onChange={(e) => updateKeyPoint(i, "point", e.target.value)}
              placeholder="Point"
              className="flex-1 p-2 border rounded"
            />
            <input
              value={kp.detail}
              onChange={(e) => updateKeyPoint(i, "detail", e.target.value)}
              placeholder="Detail"
              className="flex-1 p-2 border rounded"
            />
          </div>
        ))}
        <button onClick={addKeyPoint} className="text-blue-600 text-sm">+ Add point</button>
      </div>

      <button
        onClick={handleSave}
        disabled={saving}
        className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
      >
        {saving ? "Saving..." : "Save Changes"}
      </button>
    </div>
  );
}
