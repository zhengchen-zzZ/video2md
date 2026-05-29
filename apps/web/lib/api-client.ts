const API_BASE = "/api/v1";

export async function submitTask(url: string) {
  const res = await fetch(`${API_BASE}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.message || "Failed to submit task");
  }
  return res.json();
}

export function streamProgress(
  taskId: string,
  onEvent: (event: any) => void,
  onError: (error: Error) => void,
): EventSource {
  const source = new EventSource(`${API_BASE}/tasks/${taskId}/progress`);
  source.onmessage = (e) => {
    const data = JSON.parse(e.data);
    onEvent(data);
    if (data.stage === "done" || data.stage === "error") {
      source.close();
    }
  };
  source.onerror = () => {
    source.close();
    onError(new Error("SSE connection lost"));
  };
  return source;
}

export async function getDocument(id: string) {
  const res = await fetch(`${API_BASE}/documents/${id}`);
  if (!res.ok) throw new Error("Failed to fetch document");
  return res.json();
}

export async function updateDocument(id: string, data: any) {
  const res = await fetch(`${API_BASE}/documents/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error("Failed to update document");
  return res.json();
}

export async function listDocuments(page = 1, perPage = 20, search = "") {
  const params = new URLSearchParams({
    page: String(page),
    per_page: String(perPage),
  });
  if (search) params.set("search", search);
  const res = await fetch(`${API_BASE}/documents?${params}`);
  if (!res.ok) throw new Error("Failed to list documents");
  return res.json();
}

export async function exportDocument(id: string) {
  const res = await fetch(`${API_BASE}/documents/${id}/export`);
  if (!res.ok) throw new Error("Failed to export document");
  return res.text();
}

export async function checkVideo(platform: string, videoId: string) {
  const res = await fetch(`${API_BASE}/videos/${platform}/${videoId}`);
  if (!res.ok) return null;
  return res.json();
}
