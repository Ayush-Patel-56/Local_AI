import aiosqlite
from datetime import datetime

DB_PATH = "db/memory.db"

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS recent_commands (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    command_text TEXT,
    result_text TEXT,
    timestamp TEXT
);
"""

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(CREATE_SQL)
        await db.commit()

async def save_command(command_text: str, result_text: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO recent_commands (command_text, result_text, timestamp) VALUES (?, ?, ?)",
            (command_text, result_text, datetime.utcnow().isoformat())
        )
        await db.commit()

async def fetch_recent(limit: int = 5):
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT command_text, result_text, timestamp FROM recent_commands ORDER BY id DESC LIMIT ?",
            (limit,)
        )
        rows = await cursor.fetchall()
        return [{"command": r[0], "result": r[1], "timestamp": r[2]} for r in rows]
