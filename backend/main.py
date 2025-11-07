from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from services import ai_agent, memory_agent
from services import system_agent

app = FastAPI()

# Allow frontend to talk to backend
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
    data = await request.json()
    user_input = data.get("text", "")
    print(f"🧠 Received from frontend: {user_input}")

    # Fetch recent memory
    history = await memory_agent.fetch_recent(3)
    history_text = "\n".join([f"{h['command']} → {h['result']}" for h in history])

    # Combine user input + context
    prompt = f"Previous context:\n{history_text}\n\nNow user says: {user_input}"

    # Get AI reply from local model
    ai_reply = await ai_agent.get_ai_reply(prompt)
    print(f"🤖 AI raw reply: {ai_reply}")

    # Try to extract a JSON intent block from AI output
    intent, params, message = None, {}, ai_reply

    if "{" in ai_reply and "}" in ai_reply:
        try:
            import json
            start = ai_reply.find("{")
            end = ai_reply.rfind("}") + 1
            json_str = ai_reply[start:end]
            parsed = json.loads(json_str)
            intent = parsed.get("intent")
            params = parsed.get("params", {})
            message = parsed.get("message", ai_reply)
        except Exception as e:
            print(f"⚠️ JSON parsing failed: {e}")
            intent, params, message = None, {}, ai_reply

    # Handle system actions if AI specified an intent
    allowed_intents = {"open_app", "control_volume", "get_active_window", None}
    action_result = None

    if intent in allowed_intents:
        if intent == "open_app":
            app_name = params.get("app_name", "")
            action_result = system_agent.open_app(app_name)
            message = action_result
        elif intent == "control_volume":
            level = params.get("level", 50)
            action_result = system_agent.control_volume(level)
            message = action_result
        elif intent == "get_active_window":
            action_result = system_agent.get_active_window()
            message = action_result
        else:
            # Just a normal conversation
            pass
    else:
        message = "⚠️ Unsafe or unknown intent ignored."

    # Save to memory
    await memory_agent.save_command(user_input, message)

    # Return message to frontend
    return {"reply": message}
