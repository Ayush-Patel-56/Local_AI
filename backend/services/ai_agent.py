import asyncio

SYSTEM_PROMPT = """
You are an offline local AI assistant running on the user's Mac.
You respond naturally and concisely. If the user asks you to do something, just reply politely — 
do not run system commands yet.
"""

async def run_ollama(prompt: str, model: str = "llama3") -> str:
    """
    Calls Ollama locally using subprocess (async).
    """
    proc = await asyncio.create_subprocess_exec(
        "ollama", "run", model,
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        text=True
    )
    stdout, stderr = await proc.communicate(prompt)
    if proc.returncode != 0:
        raise RuntimeError(f"Ollama error: {stderr.strip()}")
    return stdout.strip()

async def get_ai_reply(user_input: str) -> str:
    full_prompt = f"{SYSTEM_PROMPT}\n\nUser: {user_input}\nAssistant:"
    try:
        result = await run_ollama(full_prompt)
        return result
    except Exception as e:
        return f"⚠️ AI Error: {e}"
