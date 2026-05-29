import type { PlasmoMessaging } from "@plasmohq/messaging"

const API_BASE = "http://localhost:8000/api/v1"

export const handler: PlasmoMessaging.MessageHandler = async (req, res) => {
  const { taskId } = req.body

  try {
    const response = await fetch(`${API_BASE}/tasks/${taskId}/progress`)
    if (!response.ok) {
      res.send({ error: "Failed to get task status" })
      return
    }

    // SSE stream - return the first meaningful event
    const reader = response.body?.getReader()
    if (!reader) {
      res.send({ error: "No response body" })
      return
    }

    const decoder = new TextDecoder()
    let result = ""

    while (true) {
      const { done, value } = await reader.read()
      if (done) break

      result += decoder.decode(value, { stream: true })
      const lines = result.split("\n")

      for (const line of lines) {
        if (line.startsWith("data: ")) {
          const event = JSON.parse(line.slice(6))
          res.send(event)

          if (event.stage === "done" || event.stage === "error") {
            return
          }
        }
      }
    }
  } catch (err: any) {
    res.send({ error: err.message })
  }
}
