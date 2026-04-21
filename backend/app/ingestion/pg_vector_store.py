import os
from backend.app.db.database import engine
from backend.app.ingestion.embeddings import get_embedding_function
from langchain_postgres import PGVector

COLLECTION_NAME = os.getenv("PGVECTOR_COLLECTION", "rag_collection")


def get_pgvector_store() -> PGVector:
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set")

    embeddings = get_embedding_function()

    return PGVector(
        connection=engine,
        embeddings=embeddings,
        collection_name=COLLECTION_NAME,
        use_jsonb=True,
        async_mode=True,
        create_extension=False,
    )
