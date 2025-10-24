import aiosqlite
import asyncio

DB_PATH = "data/aggregator.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS events (
            topic TEXT,
            event_id TEXT,
            timestamp TEXT,
            source TEXT,
            payload TEXT,
            PRIMARY KEY(topic, event_id)
        )
        """)
        await db.commit()

async def insert_event(event):
    async with aiosqlite.connect(DB_PATH) as db:
        try:
            await db.execute(
                "INSERT OR IGNORE INTO events (topic, event_id, timestamp, source, payload) VALUES (?, ?, ?, ?, ?)",
                (event.topic, event.event_id, event.timestamp.isoformat(), event.source, str(event.payload))
            )
            await db.commit()
            return True
        except Exception as e:
            print("DB Insert Error:", e)
            return False

async def get_events(topic=None):
    async with aiosqlite.connect(DB_PATH) as db:
        if topic:
            cursor = await db.execute("SELECT * FROM events WHERE topic=?", (topic,))
        else:
            cursor = await db.execute("SELECT * FROM events")
        rows = await cursor.fetchall()
        return rows
