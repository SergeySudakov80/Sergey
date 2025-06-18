from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.users.router import router as router_user
from src.tweets.router import tweets
from src.database import create_tables

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Создаем таблицы при старте
    await create_tables()
    yield

app = FastAPI(lifespan=lifespan)
app.include_router(router_user)
app.include_router(tweets)