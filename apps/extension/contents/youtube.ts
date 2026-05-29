import type { PlasmoCSConfig } from "plasmo"

export const config: PlasmoCSConfig = {
  matches: ["https://www.youtube.com/watch*"],
}

// Extract current YouTube video URL from the page
function getVideoUrl(): string | null {
  const url = new URL(window.location.href)
  const videoId = url.searchParams.get("v")
  if (!videoId) return null
  return `https://www.youtube.com/watch?v=${videoId}`
}

// Notify background/popup about current video
chrome.runtime.sendMessage({
  type: "video-detected",
  platform: "youtube",
  url: getVideoUrl(),
})
