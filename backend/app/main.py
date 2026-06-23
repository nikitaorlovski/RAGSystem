from fastapi import FastAPI
from backend.app.api.ask import router as ask_router
from backend.app.api.upload_file import router as upload_router
from backend.app.api.documents import router as document_router
from backend.app.api.users import router as users_router
from backend.app.api.admin import router as admin_router
from contextlib import asynccontextmanager
from sqlalchemy import text
from backend.app.db.database import engine, Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.run_sync(Base.metadata.create_all)

        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS langchain_pg_collection (
                uuid UUID PRIMARY KEY,
                name VARCHAR NOT NULL UNIQUE,
                cmetadata JSONB
            );
        """))

        await conn.execute(text("""
            CREATE TABLE IF NOT EXISTS langchain_pg_embedding (
                id VARCHAR PRIMARY KEY,
                collection_id UUID REFERENCES langchain_pg_collection(uuid),
                embedding vector(768),
                document VARCHAR,
                cmetadata JSONB,
                fts_vector tsvector
            );
        """))

        await conn.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_langchain_fts
            ON langchain_pg_embedding USING GIN (fts_vector);
        """))

        await conn.execute(text("""
            CREATE OR REPLACE FUNCTION update_fts_vector()
            RETURNS TRIGGER AS $func$
            BEGIN
                NEW.fts_vector := to_tsvector('russian', COALESCE(NEW.document, ''));
                RETURN NEW;
            END;
            $func$ LANGUAGE plpgsql;
        """))

        await conn.execute(text("""
            DROP TRIGGER IF EXISTS trg_fts_update ON langchain_pg_embedding;
            CREATE TRIGGER trg_fts_update
            BEFORE INSERT OR UPDATE ON langchain_pg_embedding
            FOR EACH ROW
            EXECUTE FUNCTION update_fts_vector();
        """))

        await conn.execute(text("""
            UPDATE langchain_pg_embedding
            SET fts_vector = to_tsvector('russian', COALESCE(document, ''))
            WHERE fts_vector IS NULL;
        """))

    print("DB Initialized (with FTS support)")
    yield


app = FastAPI(lifespan=lifespan)

app.include_router(ask_router)
app.include_router(document_router)
app.include_router(upload_router)
app.include_router(users_router)
app.include_router(admin_router)
