from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_chats import router as chats_router
from app.api.routes_drafts import router as drafts_router
from app.api.routes_platforms import router as platforms_router
from app.api.routes_settings import router as settings_router
from app.api.routes_system import router as system_router
from app.utils.logging import setup_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    yield


app = FastAPI(
    title="Dating Copilot API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chats_router)
app.include_router(drafts_router)
app.include_router(platforms_router)
app.include_router(settings_router)
app.include_router(system_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
