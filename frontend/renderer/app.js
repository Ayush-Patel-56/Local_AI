// element refs
const chatArea = document.getElementById("chatArea");
const input = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const hideBtn = document.getElementById("hideBtn");
const bubble = document.getElementById("bubble");
const header = document.getElementById("header");
const footer = document.getElementById("footer");
const micBtn = document.getElementById("micBtn");

const BACKEND_URL = "http://localhost:8000/execute";
const VOICE_URL = "http://localhost:8000/voice_mode";

// helper: append messages
function appendMessage(text, sender = "ai") {
  const el = document.createElement("div");
  el.className = sender === "ai" ? "ai-message" : "user-message";
  el.textContent = text;
  const wrap = document.createElement("div");
  wrap.style.display = "flex";
  wrap.style.justifyContent = sender === "ai" ? "flex-start" : "flex-end";
  wrap.appendChild(el);
  chatArea.appendChild(wrap);
  chatArea.scrollTop = chatArea.scrollHeight;
}

// dynamic textarea height (auto-grow)
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(160, input.scrollHeight) + "px";
});

// send logic
async function sendMessage() {
  const txt = input.value.trim();
  if (!txt) return;
  appendMessage(txt, "user");
  input.value = "";
  input.style.height = "44px";
  appendMessage("🤔 Thinking...", "ai");

  try {
    const res = await fetch(BACKEND_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: txt })
    });
    const data = await res.json();
    const last = chatArea.querySelectorAll("div > .ai-message");
    if (last.length) last[last.length - 1].textContent = data.reply || "⚠️ No response";
    else appendMessage(data.reply || "⚠️ No response", "ai");
  } catch (e) {
    console.error("Fetch error:", e);
    const last = chatArea.querySelectorAll("div > .ai-message");
    if (last.length) last[last.length - 1].textContent = `❌ Backend not reachable (${e.message})`;
    else appendMessage(`❌ Backend not reachable (${e.message})`, "ai");
  }
}

sendBtn.addEventListener("click", sendMessage);
input.addEventListener("keydown", (ev) => {
  if (ev.key === "Enter" && !ev.shiftKey) {
    ev.preventDefault();
    sendMessage();
  }
});

// mic button - triggers backend /voice_mode
micBtn.addEventListener("click", async () => {
  appendMessage("🎤 Listening...", "ai");
  try {
    const res = await fetch(VOICE_URL);
    const data = await res.json();
    const last = chatArea.querySelectorAll("div > .ai-message");
    if (last.length) last[last.length - 1].textContent = data.reply || "⚠️ No voice reply";
    else appendMessage(data.reply || "⚠️ No voice reply", "ai");
  } catch (e) {
    console.error("Voice fetch error:", e);
    appendMessage(`❌ Voice failed (${e.message})`, "ai");
  }
});

// hide / bubble controls
hideBtn.addEventListener("click", () => {
  if (window.electronAPI) window.electronAPI.toggleHide();
});

// bubble click toggles back
bubble.addEventListener("click", () => {
  if (window.electronAPI) window.electronAPI.toggleHide();
});

// support bubble drag (mouse) - only when bubble visible
let isDragging = false;
bubble.addEventListener("mousedown", (e) => {
  isDragging = true;
  if (window.electronAPI) window.electronAPI.bubbleDragStart({ x: e.screenX, y: e.screenY });
});
window.addEventListener("mousemove", (e) => {
  if (isDragging && window.electronAPI) window.electronAPI.bubbleDragMove({ x: e.screenX, y: e.screenY });
});
window.addEventListener("mouseup", () => {
  if (isDragging && window.electronAPI) {
    isDragging = false;
    window.electronAPI.bubbleDragEnd();
  }
});

// react to IPC from main for bubble mode and voice trigger
if (window.electronAPI) {
  window.electronAPI.onEnterBubbleMode(() => {
    header.classList.add("hidden");
    footer.classList.add("hidden");
    chatArea.classList.add("hidden");
    bubble.classList.remove("hidden");
    gsap.fromTo(bubble, { scale: 0.9, opacity: 0.8 }, { scale: 1, opacity: 1, duration: 0.32, ease: "back.out(2)" });
  });

  window.electronAPI.onExitBubbleMode(() => {
    header.classList.remove("hidden");
    footer.classList.remove("hidden");
    chatArea.classList.remove("hidden");
    bubble.classList.add("hidden");
    gsap.fromTo("#app", { scale: 0.96, opacity: 0.9 }, { scale: 1, opacity: 1, duration: 0.28, ease: "power2.out" });
    setTimeout(() => input.focus(), 220);
  });

  // triggered by tray context menu or global shortcut
  window.electronAPI.onTriggerVoiceMode(() => {
    // simulate the mic click
    micBtn.click();
  });
}

// initial small animation
window.onload = () => {
  gsap.fromTo("#app", { opacity: 0, scale: 0.96 }, { opacity: 1, scale: 1, duration: 0.6, ease: "power2.out" });
};
