import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from app.config import get_settings
from app.db import sqlite
from app.router import router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)

logger = logging.getLogger("url_shortener")

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    sqlite.connect(settings.database_path)
    sqlite.init_db()
    logger.info("app_started db=%s", settings.database_path)

    yield

    sqlite.disconnect()
    logger.info("app_stopped")
app = FastAPI(
    title="URL Shortener", version="0.1.0", lifespan=lifespan,
)
app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        reload=True,
    )