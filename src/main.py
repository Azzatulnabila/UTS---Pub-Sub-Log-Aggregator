from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.models import Event, Stats
from src.consumer import queue, consumer_loop, stats
from src.database import init_db
import asyncio

app = FastAPI(title="UTS Aggregator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.on_event("startup")
async def startup_event():
    await init_db()
    asyncio.create_task(consumer_loop())

@app.post("/publish")
async def publish_event(event: Event):
    await queue.put(event)
    return {"status": "accepted"}

@app.get("/events")
async def get_events():
    from src.database import get_events
    data = await get_events()
    return data

@app.get("/stats")
async def get_stats():
    from src.utils import uptime
    return {
        "received": stats["received"],
        "unique_processed": stats["unique_processed"],
        "duplicate_dropped": stats["duplicate_dropped"],
        "topics": list(stats["topics"]),
        "uptime": uptime()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host="0.0.0.0", port=8080, reload=True)
