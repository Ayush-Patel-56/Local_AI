// frontend/renderer/app.js

const BACKEND_TEXT_URL = "http://127.0.0.1:8000/execute";
const BACKEND_VOICE_URL = "http://127.0.0.1:8000/voice_mode";

const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");
const hideBtn = document.getElementById("hide-btn");
const voiceBtn = document.getElementById("voice-btn");

function appendMessage(text, sender = "ai") {
  const msg = document.createElement("div");
  msg.classList.add("message", sender);
  msg.textContent = text;
  chatBox.appendChild(msg);
  chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
  const text = userInput.value.trim();
  if (!text) return;

  appendMessage(text, "user");
  userInput.value = "";

  try {
    const response = await fetch(BACKEND_TEXT_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    const data = await response.json();
    appendMessage(data.reply || "No response.", "ai");
  } catch (err) {
    appendMessage("⚠️ Backend not reachable.", "ai");
  }
}

sendBtn.addEventListener("click", sendMessage);
userInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter") sendMessage();
});

hideBtn.addEventListener("click", () => {
  window.electronAPI.toggleHide();
});

// 🎙️ Voice Mode Trigger
voiceBtn.addEventListener("click", async () => {
  appendMessage("🎙️ Listening...", "ai");
  voiceBtn.disabled = true;
  voiceBtn.classList.add("listening");

  try {
    const response = await fetch(BACKEND_VOICE_URL);
    const data = await response.json();
    appendMessage(data.reply || "No speech detected.", "ai");
  } catch (err) {
    appendMessage("⚠️ Voice mode failed. Is backend running?", "ai");
  } finally {
    voiceBtn.disabled = false;
    voiceBtn.classList.remove("listening");
  }
});


// IPC from main (global shortcut)
window.electronAPI?.onVoiceMode(() => {
  voiceBtn.click();
});
