"use client";

import { useRouter } from "next/navigation";
import { DocumentList } from "../../components/document-list";

export default function DocumentsPage() {
  const router = useRouter();

  return (
    <div className="max-w-4xl mx-auto p-8">
      <h1 className="text-2xl font-bold mb-6">Documents</h1>
      <DocumentList onSelect={(id) => router.push(`/documents/${id}`)} />
    </div>
  );
}
