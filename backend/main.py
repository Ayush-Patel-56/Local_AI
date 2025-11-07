from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Allow frontend access (Electron runs on another port)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # You can restrict later to localhost
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/ping")
def ping():
    return {"status": "ok"}

@app.post("/execute")
async def execute_command(request: Request):
    data = await request.json()
    user_input = data.get("text", "")

    print(f"Received from frontend: {user_input}")

    # For now, just respond with dummy message
    response = {
        "reply": f"Command '{user_input}' received successfully."
    }
    return response
