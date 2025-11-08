// frontend/preload.js
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("electronAPI", {
  toggleHide: () => ipcRenderer.send("toggle-hide"),
  triggerVoiceMode: () => ipcRenderer.send("trigger-voice-mode"),
  onVoiceMode: (callback) => ipcRenderer.on("trigger-voice-mode", callback),
});
