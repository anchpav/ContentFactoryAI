from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import bot_app, router
from app.db.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await bot_app.initialize()
    await bot_app.start()
    try:
        yield
    finally:
        await bot_app.stop()
        await bot_app.shutdown()


app = FastAPI(title="Career Assistant Telegram SaaS", version="1.0.0", lifespan=lifespan)
app.include_router(router)
