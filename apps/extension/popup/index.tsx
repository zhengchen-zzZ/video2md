import { useState } from "react"

const API_BASE = "http://localhost:8000/api/v1"

function IndexPopup() {
  const [url, setUrl] = useState("")
  const [loading, setLoading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [stageLabel, setStageLabel] = useState("")
  const [markdown, setMarkdown] = useState("")
  const [error, setError] = useState("")
  const [copied, setCopied] = useState(false)

  // Try to get current tab URL on mount
  useState(() => {
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      const tab = tabs[0]
      if (tab?.url) {
        const ytMatch = tab.url.match(/youtube\.com\/watch\?v=([a-zA-Z0-9_-]{11})/)
        const biliMatch = tab.url.match(/bilibili\.com\/video\/(BV[a-zA-Z0-9]+)/)
        if (ytMatch || biliMatch) {
          setUrl(tab.url)
        }
      }
    })
  })

  const handleSubmit = async () => {
    if (!url.trim()) return
    setLoading(true)
    setError("")
    setProgress(0)
    setStageLabel("Submitting...")
    setMarkdown("")

    try {
      // Submit task
      const res = await fetch(`${API_BASE}/tasks`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: url.trim() }),
      })
      const data = await res.json()

      if (!res.ok) {
        setError(data.message || "Failed to submit")
        setLoading(false)
        return
      }

      if (data.status === "cached" && data.document_id) {
        await fetchDocument(data.document_id)
        return
      }

      // Poll progress via SSE
      const source = new EventSource(`${API_BASE}/tasks/${data.task_id}/progress`)
      source.onmessage = (e) => {
        const event = JSON.parse(e.data)
        if (event.stage_label) setStageLabel(event.stage_label)
        if (event.progress !== undefined) setProgress(event.progress)

        if (event.stage === "done" && event.document_id) {
          source.close()
          fetchDocument(event.document_id)
        }
        if (event.stage === "error") {
          source.close()
          setError(event.error || "Processing failed")
          setLoading(false)
        }
      }
      source.onerror = () => {
        source.close()
        setError("Connection lost")
        setLoading(false)
      }
    } catch (err: any) {
      setError(err.message)
      setLoading(false)
    }
  }

  const fetchDocument = async (docId: string) => {
    try {
      const res = await fetch(`${API_BASE}/documents/${docId}`)
      const doc = await res.json()
      setMarkdown(doc.markdown_raw)
    } catch {
      setError("Failed to fetch document")
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = () => {
    navigator.clipboard.writeText(markdown)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  return (
    <div style={{ width: 400, padding: 16, fontFamily: "system-ui, sans-serif" }}>
      <h2 style={{ margin: "0 0 12px", fontSize: 18 }}>Video2MD</h2>

      {error && <div style={{ color: "red", marginBottom: 8 }}>{error}</div>}

      {!markdown && (
        <>
          <input
            type="url"
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="Video URL..."
            style={{ width: "100%", padding: 8, marginBottom: 8, boxSizing: "border-box" }}
            disabled={loading}
          />
          <button
            onClick={handleSubmit}
            disabled={loading || !url.trim()}
            style={{ width: "100%", padding: 8, cursor: loading ? "not-allowed" : "pointer" }}
          >
            {loading ? stageLabel || "Processing..." : "Generate Markdown"}
          </button>
          {loading && (
            <div style={{ marginTop: 8 }}>
              <div style={{ background: "#e5e7eb", borderRadius: 4, height: 6 }}>
                <div style={{ background: "#2563eb", height: 6, borderRadius: 4, width: `${progress}%`, transition: "width 0.3s" }} />
              </div>
              <p style={{ textAlign: "center", fontSize: 12, color: "#6b7280", marginTop: 4 }}>{progress}%</p>
            </div>
          )}
        </>
      )}

      {markdown && (
        <>
          <div style={{ maxHeight: 300, overflow: "auto", border: "1px solid #e5e7eb", borderRadius: 4, padding: 8, fontSize: 12, whiteSpace: "pre-wrap" }}>
            {markdown}
          </div>
          <button
            onClick={handleCopy}
            style={{ width: "100%", padding: 8, marginTop: 8, cursor: "pointer" }}
          >
            {copied ? "Copied!" : "Copy Markdown"}
          </button>
          <button
            onClick={() => { setMarkdown(""); setProgress(0); }}
            style={{ width: "100%", padding: 8, marginTop: 4, cursor: "pointer" }}
          >
            New Video
          </button>
        </>
      )}
    </div>
  )
}

export default IndexPopup
