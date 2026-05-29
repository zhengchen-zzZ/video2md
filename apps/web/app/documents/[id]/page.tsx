"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getDocument, updateDocument, exportDocument } from "../../../lib/api-client";
import { MarkdownViewer } from "../../../components/markdown-viewer";
import { MarkdownEditor } from "../../../components/markdown-editor";

export default function DocumentPage({ params }: { params: { id: string } }) {
  const router = useRouter();
  const [doc, setDoc] = useState<any>(null);
  const [editing, setEditing] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getDocument(params.id)
      .then(setDoc)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [params.id]);

  const handleSave = async (data: any) => {
    await updateDocument(params.id, data);
    const updated = await getDocument(params.id);
    setDoc(updated);
    setEditing(false);
  };

  const handleExport = async () => {
    const md = await exportDocument(params.id);
    const blob = new Blob([md], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${doc.title || "document"}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (loading) return <div className="p-8 text-center text-gray-500">Loading...</div>;
  if (error) return <div className="p-8 text-center text-red-600">{error}</div>;
  if (!doc) return null;

  return (
    <div className="max-w-4xl mx-auto p-8">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">{doc.title}</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setEditing(!editing)}
            className="px-4 py-2 border rounded-lg hover:bg-gray-50"
          >
            {editing ? "View" : "Edit"}
          </button>
          <button onClick={handleExport} className="px-4 py-2 bg-gray-800 text-white rounded-lg hover:bg-gray-900">
            Export .md
          </button>
        </div>
      </div>

      {editing ? (
        <MarkdownEditor document={doc} onSave={handleSave} />
      ) : (
        <MarkdownViewer content={doc.markdown_raw} />
      )}
    </div>
  );
}
