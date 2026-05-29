import { relayMessages } from "@plasmohq/messaging"

// Relay all messages from popup/content scripts
relayMessages()

// Extension install/update handler
chrome.runtime.onInstalled.addListener(() => {
  console.log("Video2MD extension installed")
})
