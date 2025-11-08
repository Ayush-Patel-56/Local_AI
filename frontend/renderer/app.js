async function sendCommand() {
  const input = document.getElementById("userInput").value;
  const resBox = document.getElementById("response");

  try {
    const res = await fetch("http://127.0.0.1:8000/execute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: input })
    });

    const data = await res.json();
    resBox.textContent = data.reply;
  } catch (err) {
    resBox.textContent = "Backend not reachable 😕";
    console.error(err);
  }
}

document.getElementById("sendBtn").addEventListener("click", sendCommand);


async function triggerVoiceMode() {
  const resBox = document.getElementById("response");
  resBox.innerText = "🎙️ Listening...";
  
  const res = await fetch("http://127.0.0.1:8000/voice_mode");
  const data = await res.json();
  
  resBox.innerText = "🧠 " + data.reply;
}

document.addEventListener("keydown", (e) => {
  if (e.metaKey && e.shiftKey && e.key.toLowerCase() === "v") {
    triggerVoiceMode();
  }
});
