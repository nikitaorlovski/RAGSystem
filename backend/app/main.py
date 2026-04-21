from fastapi import FastAPI
from backend.app.api.ask import router as ask_router
from backend.app.api.upload_file import router as upload_router
from backend.app.api.documents import router as document_router
from contextlib import asynccontextmanager
from sqlalchemy import text
from backend.app.db.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)
    print("DB Initialized")
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(ask_router)
app.include_router(document_router)
app.include_router(upload_router)
