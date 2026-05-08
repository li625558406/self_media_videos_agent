from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.models.database import init_db
from app.settings import settings
from app.api import projects, transcript, videos, config, generation, ws, settings_api


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    settings.load_persisted()
    yield


app = FastAPI(title="Douyin Video Creator", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects.router)
app.include_router(transcript.router)
app.include_router(videos.router)
app.include_router(config.router)
app.include_router(generation.router)
app.include_router(ws.router)
app.include_router(settings_api.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
