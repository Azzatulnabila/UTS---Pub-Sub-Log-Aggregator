import asyncio
from src.database import insert_event
from src.models import Event

queue = asyncio.Queue()
stats = {
    "received": 0,
    "unique_processed": 0,
    "duplicate_dropped": 0,
    "topics": set()
}

async def consumer_loop():
    while True:
        event: Event = await queue.get()
        stats["received"] += 1
        inserted = await insert_event(event)
        if inserted:
            stats["unique_processed"] += 1
            stats["topics"].add(event.topic)
        else:
            stats["duplicate_dropped"] += 1
            print(f"Duplicate detected: {event.event_id}")
        queue.task_done()
