import os
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as aioredis
from .routers import prices, simulate

_redis_client = None


def get_redis():
    return _redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    global _redis_client
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
    _redis_client = aioredis.from_url(redis_url, decode_responses=False)
    yield
    if _redis_client:
        await _redis_client.aclose()


app = FastAPI(title="Dynamic Pricing Engine", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])
app.include_router(prices.router)
app.include_router(simulate.router)


@app.get("/health")
async def health_check():
    redis_status = "disconnected"
    if _redis_client:
        try:
            await _redis_client.ping()
            redis_status = "connected"
        except Exception:
            pass
    return {"status": "ok", "redis": redis_status}


_static = os.path.join(os.path.dirname(__file__), "..", "..", "frontend", "out")
if os.path.isdir(_static):
    app.mount("/", StaticFiles(directory=_static, html=True), name="static")