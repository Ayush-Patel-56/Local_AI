from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json

from services import ai_agent, memory_agent, system_agent, voice_agent

app = FastAPI()

# Allow frontend to talk to backend (Electron)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def on_startup():
    await memory_agent.init_db()


@app.get("/ping")
def ping():
    return {"status": "ok"}


@app.post("/execute")
async def execute(request: Request):
    """
    Handles both rule-based commands (fast) and AI-based reasoning (fallback).
    """
    data = await request.json()
    user_input = data.get("text", "").strip()
    print(f"🧠 Received from frontend: {user_input}")

    message = await handle_command(user_input)
    await memory_agent.save_command(user_input, message)
    return {"reply": message}


@app.get("/voice_mode")
async def voice_mode():
    """
    Listens via microphone, processes through the same command logic,
    and speaks the AI/system response.
    """
    print("🎙️ Listening for voice input...")
    heard_text = voice_agent.listen_once()

    if not heard_text:
        voice_agent.speak("Sorry, I didn’t catch that.")
        return {"reply": "❌ No speech detected."}

    print(f"🎧 Heard: {heard_text}")

    message = await handle_command(heard_text)
    voice_agent.speak(message)
    await memory_agent.save_command(heard_text, message)

    return {"reply": message}


async def handle_command(user_input: str) -> str:
    """
    Shared logic for both text and voice commands.
    First tries rule-based actions, then falls back to AI reasoning.
    """
    text_lower = user_input.lower()

    # --- OPEN / LAUNCH APP ---
    if any(word in text_lower for word in ["open ", "launch ", "start "]):
        app_name = (
            text_lower.replace("open", "")
            .replace("launch", "")
            .replace("start", "")
            .strip()
            .title()
        )
        return system_agent.open_app(app_name)

    # --- CONTROL VOLUME ---
    if "volume" in text_lower:
        import re
        match = re.search(r"\b(\d{1,3})\b", text_lower)
        level = int(match.group(1)) if match else 50
        return system_agent.control_volume(level)

    # --- CHECK ACTIVE WINDOW ---
    if any(word in text_lower for word in ["active window", "which window", "what window", "frontmost app"]):
        return system_agent.get_active_window()

    # 🧠 FALLBACK TO AI (complex intent)
    history = await memory_agent.fetch_recent(3)
    history_text = "\n".join([f"{h['command']} → {h['result']}" for h in history])
    prompt = f"Previous context:\n{history_text}\n\nNow user says: {user_input}"

    ai_reply = await ai_agent.get_ai_reply(prompt)
    print(f"🤖 AI raw reply: {ai_reply}")

    # Try to extract intent JSON
    intent, params, message = None, {}, ai_reply
    if "{" in ai_reply and "}" in ai_reply:
        try:
            start = ai_reply.find("{")
            end = ai_reply.rfind("}") + 1
            parsed = json.loads(ai_reply[start:end])
            intent = parsed.get("intent")
            params = parsed.get("params", {})
            message = parsed.get("message", ai_reply)
        except Exception as e:
            print(f"⚠️ JSON parsing failed: {e}")

    allowed_intents = {"open_app", "control_volume", "get_active_window", None}
    if intent in allowed_intents:
        if intent == "open_app":
            app_name = params.get("app_name", "")
            message = system_agent.open_app(app_name)
        elif intent == "control_volume":
            level = params.get("level", 50)
            message = system_agent.control_volume(level)
        elif intent == "get_active_window":
            message = system_agent.get_active_window()

    return message
