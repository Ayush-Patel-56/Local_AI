from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from services import ai_agent, memory_agent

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

    # Fetch memory
    history = await memory_agent.fetch_recent(3)
    history_text = "\n".join([f"{h['command']} → {h['result']}" for h in history])

    # Combine user input + context
    prompt = f"Previous context:\n{history_text}\n\nNow user says: {user_input}"

    # Call local model
    ai_reply = await ai_agent.get_ai_reply(prompt)

    # Save conversation to DB
    await memory_agent.save_command(user_input, ai_reply)

    return {"reply": ai_reply}
