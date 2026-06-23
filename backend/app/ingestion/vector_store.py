import os
import concurrent.futures
from backend.app.ingestion.pg_vector_store import get_pgvector_store_sync


_executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)


def add_to_vector_store(chunks) -> None:
    source = chunks[0].metadata["source"]

    ids = []
    for i, chunk in enumerate(chunks):
        page = chunk.metadata.get("page", 0)
        source_file = os.path.basename(source)

        chunk_id = f"{i}"
        source_ref = f"{source_file}:{page}:{chunk_id}"

        chunk.metadata.update(
            {
                "chunk_id": chunk_id,
                "source_ref": source_ref,
                "source_file": source_file,
            }
        )

        ids.append(source_ref)

    _executor.submit(_add_sync, chunks, ids).result()
    print(f"✅ Документ добавлен в PGVector: {source}")


def _add_sync(chunks, ids):
    db = get_pgvector_store_sync()
    db.add_documents(documents=chunks, ids=ids)