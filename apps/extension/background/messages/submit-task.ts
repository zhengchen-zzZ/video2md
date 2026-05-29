import type { PlasmoMessaging } from "@plasmohq/messaging"

const API_BASE = "http://localhost:8000/api/v1"

export const handler: PlasmoMessaging.MessageHandler = async (req, res) => {
  const { url } = req.body

  try {
    const response = await fetch(`${API_BASE}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    })

    if (!response.ok) {
      const err = await response.json()
      res.send({ error: err.message || "Failed to submit task" })
      return
    }

    const data = await response.json()
    res.send(data)
  } catch (err: any) {
    res.send({ error: err.message })
  }
}
