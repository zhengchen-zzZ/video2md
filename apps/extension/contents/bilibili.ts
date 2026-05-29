import type { PlasmoCSConfig } from "plasmo"

export const config: PlasmoCSConfig = {
  matches: ["https://www.bilibili.com/video/*"],
}

// Extract current Bilibili video URL from the page
function getVideoUrl(): string | null {
  const match = window.location.pathname.match(/\/video\/(BV[a-zA-Z0-9]+)/)
  if (!match) return null
  return `https://www.bilibili.com/video/${match[1]}`
}

// Notify background/popup about current video
chrome.runtime.sendMessage({
  type: "video-detected",
  platform: "bilibili",
  url: getVideoUrl(),
})
