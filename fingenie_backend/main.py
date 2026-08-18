from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from db import Base, engine
from routers import users, lessons, quizzes, tips, groups, quests, wallet, leaderboard, progress, media
from tasks import start_scheduler
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("fingenie")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    Base.metadata.create_all(bind=engine)
    start_scheduler()
    logger.info("FinGenie API started ✔")
    yield
    # Shutdown
    logger.info("FinGenie API shutting down")


app = FastAPI(
    title       = "FinGenie API",
    version     = "1.0.0",
    description = "Financial literacy platform for kids, tweens & teens",
    lifespan    = lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins     = origins,
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────
app.include_router(users.router)
app.include_router(lessons.router)
app.include_router(quizzes.router)
app.include_router(tips.router)
app.include_router(groups.router)
app.include_router(quests.router)
app.include_router(wallet.router)
app.include_router(leaderboard.router)
app.include_router(progress.router)
app.include_router(media.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "service": "FinGenie API", "version": "1.0.0"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
