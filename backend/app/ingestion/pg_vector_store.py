import os
import re
from dataclasses import dataclass
from backend.app.db.database import engine, AsyncSessionLocal
from backend.app.ingestion.embeddings import get_embedding_function
from langchain_postgres import PGVector
from langchain_core.documents import Document
from sqlalchemy import text

COLLECTION_NAME = os.getenv("PGVECTOR_COLLECTION", "rag_collection")
RRF_K = 60


@dataclass
class SearchResult:
    doc_id: str
    page_content: str
    metadata: dict
    vector_rank: int | None = None
    fts_rank: int | None = None

    @property
    def rrf_score(self) -> float:
        score = 0.0
        if self.vector_rank is not None:
            score += 1.0 / (RRF_K + self.vector_rank)
        if self.fts_rank is not None:
            score += 1.0 / (RRF_K + self.fts_rank)
        return score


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


def get_pgvector_store_sync() -> PGVector:
    from sqlalchemy import create_engine

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is not set")

    sync_url = database_url.replace("postgresql+asyncpg", "postgresql")
    sync_engine = create_engine(sync_url)

    embeddings = get_embedding_function()

    return PGVector(
        connection=sync_engine,
        embeddings=embeddings,
        collection_name=COLLECTION_NAME,
        use_jsonb=True,
        async_mode=False,
        create_extension=False,
    )


def delete_vectors_by_source(filename: str) -> None:
    from sqlalchemy import create_engine, text

    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        return

    sync_engine = create_engine(database_url)
    with sync_engine.connect() as conn:
        conn.execute(
            text("DELETE FROM langchain_pg_embedding WHERE cmetadata->>'source_file' = :filename"),
            {"filename": filename}
        )
        conn.commit()
    sync_engine.dispose()


def _sanitize_fts_query(query: str) -> str:
    query = re.sub(r'[&|!():*<>\'\\"]', ' ', query)
    query = ' '.join(query.split())
    return query


async def hybrid_search(query_text: str, k: int = 20, vector_weight: float = 0.5, fts_weight: float = 0.5) -> list[Document]:
    top_n = k * 2

    embeddings = get_embedding_function()
    query_embedding = embeddings.embed_query(query_text)

    embedding_str = f"[{','.join(str(v) for v in query_embedding)}]"

    sanitized_query = _sanitize_fts_query(query_text)
    fts_query = ' & '.join(sanitized_query.split()) if sanitized_query else ''

    vector_sql = text("""
        SELECT e.id, e.document as page_content, e.cmetadata,
               ROW_NUMBER() OVER (ORDER BY e.embedding <=> :embedding) as vec_rank
        FROM langchain_pg_embedding e
        JOIN langchain_pg_collection c ON e.collection_id = c.uuid
        WHERE c.name = :collection
        ORDER BY e.embedding <=> :embedding
        LIMIT :limit
    """)

    fts_sql = text("""
        SELECT e.id, e.document as page_content, e.cmetadata,
               ROW_NUMBER() OVER (ORDER BY ts_rank(e.fts_vector, plainto_tsquery('russian', :fts_query)) DESC) as fts_rank
        FROM langchain_pg_embedding e
        JOIN langchain_pg_collection c ON e.collection_id = c.uuid
        WHERE c.name = :collection
          AND e.fts_vector @@ plainto_tsquery('russian', :fts_query)
        ORDER BY ts_rank(e.fts_vector, plainto_tsquery('russian', :fts_query)) DESC
        LIMIT :limit
    """)

    vector_results: list[SearchResult] = []
    fts_results: list[SearchResult] = []

    async with AsyncSessionLocal() as session:
        vec_result = await session.execute(vector_sql, {
            "embedding": embedding_str,
            "collection": COLLECTION_NAME,
            "limit": top_n,
        })
        for row in vec_result:
            vector_results.append(SearchResult(
                doc_id=str(row.id),
                page_content=row.page_content or "",
                metadata=dict(row.cmetadata) if row.cmetadata else {},
                vector_rank=row.vec_rank,
            ))

        if fts_query:
            fts_result = await session.execute(fts_sql, {
                "fts_query": fts_query,
                "collection": COLLECTION_NAME,
                "limit": top_n,
            })
            for row in fts_result:
                fts_results.append(SearchResult(
                    doc_id=str(row.id),
                    page_content=row.page_content or "",
                    metadata=dict(row.cmetadata) if row.cmetadata else {},
                    fts_rank=row.fts_rank,
                ))

    combined: dict[str, SearchResult] = {}
    for r in vector_results:
        combined[r.doc_id] = SearchResult(
            doc_id=r.doc_id,
            page_content=r.page_content,
            metadata=r.metadata,
            vector_rank=r.vector_rank,
        )
    for r in fts_results:
        if r.doc_id in combined:
            combined[r.doc_id].fts_rank = r.fts_rank
        else:
            combined[r.doc_id] = SearchResult(
                doc_id=r.doc_id,
                page_content=r.page_content,
                metadata=r.metadata,
                fts_rank=r.fts_rank,
            )

    sorted_results = sorted(combined.values(), key=lambda x: x.rrf_score, reverse=True)

    final_results = []
    for r in sorted_results[:k]:
        doc = Document(
            page_content=r.page_content,
            metadata=r.metadata,
        )
        doc.metadata["_rrf_score"] = r.rrf_score
        doc.metadata["_vector_rank"] = r.vector_rank
        doc.metadata["_fts_rank"] = r.fts_rank
        final_results.append(doc)

    return final_results
