import asyncio

SYSTEM_PROMPT = """
You are a local AI assistant running on the user's Mac.

If the user asks you to perform a system action such as opening an app,
adjusting volume, or checking the active window, respond ONLY with a JSON object
in the following format (no extra text):

{
  "intent": "<one of: open_app, control_volume, get_active_window>",
  "params": { ... },
  "message": "<short natural language confirmation>"
}

Examples:
User: open Spotify
Assistant:
{
  "intent": "open_app",
  "params": {"app_name": "Spotify"},
  "message": "✅ Opening Spotify."
}

User: set volume to 50
Assistant:
{
  "intent": "control_volume",
  "params": {"level": 50},
  "message": "🔊 Volume set to 50%."
}

For general chat, just reply in plain text.
"""


async def run_ollama(prompt: str, model: str = "llama3") -> str:
    """
    Calls Ollama locally using subprocess (async).
    """
    # Launch ollama process
    proc = await asyncio.create_subprocess_exec(
        "ollama", "run", model,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )

    # Send prompt to Ollama
    stdout, stderr = await proc.communicate(input=prompt.encode("utf-8"))

    # Check for errors
    if proc.returncode != 0:
        raise RuntimeError(f"Ollama error: {stderr.decode().strip()}")

    # Decode model output
    return stdout.decode().strip()

async def get_ai_reply(user_input: str) -> str:
    full_prompt = f"{SYSTEM_PROMPT}\n\nUser: {user_input}\nAssistant:"
    try:
        result = await run_ollama(full_prompt)
        return result
    except Exception as e:
        return f"⚠️ AI Error: {e}"
