const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("electronAPI", {
  toggleHide: () => ipcRenderer.send("toggle-hide"),
  onEnterBubbleMode: (cb) => ipcRenderer.on("enter-bubble-mode", cb),
  onExitBubbleMode: (cb) => ipcRenderer.on("exit-bubble-mode", cb),
  onTriggerVoiceMode: (cb) => ipcRenderer.on("trigger-voice-mode", cb),

  // bubble drag (renderer uses these to send coords)
  bubbleDragStart: (pos) => ipcRenderer.send("bubble-drag-start", pos),
  bubbleDragMove: (pos) => ipcRenderer.send("bubble-drag-move", pos),
  bubbleDragEnd: () => ipcRenderer.send("bubble-drag-end"),
});
