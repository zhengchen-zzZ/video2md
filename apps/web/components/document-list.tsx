"use client";

import { useEffect, useState } from "react";
import { listDocuments } from "../lib/api-client";

interface DocumentListProps {
  onSelect: (id: string) => void;
}

export function DocumentList({ onSelect }: DocumentListProps) {
  const [documents, setDocuments] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  const fetchDocs = async () => {
    setLoading(true);
    try {
      const res = await listDocuments(page, 20, search);
      setDocuments(res.items);
      setTotal(res.total);
    } catch {
      // ignore
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchDocs(); }, [page]);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    fetchDocs();
  };

  return (
    <div>
      <form onSubmit={handleSearch} className="flex gap-2 mb-4">
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search documents..."
          className="flex-1 px-3 py-2 border rounded-lg"
        />
        <button type="submit" className="px-4 py-2 bg-gray-100 rounded-lg hover:bg-gray-200">Search</button>
      </form>

      {loading ? (
        <p className="text-gray-500">Loading...</p>
      ) : documents.length === 0 ? (
        <p className="text-gray-500">No documents yet.</p>
      ) : (
        <div className="space-y-3">
          {documents.map((doc) => (
            <div
              key={doc.id}
              onClick={() => onSelect(doc.id)}
              className="p-4 border rounded-lg hover:bg-gray-50 cursor-pointer flex items-center gap-4"
            >
              {doc.video?.thumbnail_url && (
                <img src={doc.video.thumbnail_url} alt="" className="w-24 h-14 object-cover rounded" />
              )}
              <div className="flex-1">
                <h3 className="font-medium">{doc.title}</h3>
                <p className="text-sm text-gray-500">{doc.video?.platform} · {new Date(doc.created_at).toLocaleDateString()}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {total > 20 && (
        <div className="flex gap-2 mt-4 justify-center">
          <button
            onClick={() => setPage(page - 1)}
            disabled={page <= 1}
            className="px-3 py-1 border rounded disabled:opacity-50"
          >
            Previous
          </button>
          <span className="px-3 py-1">Page {page}</span>
          <button
            onClick={() => setPage(page + 1)}
            disabled={page * 20 >= total}
            className="px-3 py-1 border rounded disabled:opacity-50"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
