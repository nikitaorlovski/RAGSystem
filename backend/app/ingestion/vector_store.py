import os
from backend.app.ingestion.pg_vector_store import get_pgvector_store


def add_to_vector_store(chunks) -> None:
    db = get_pgvector_store()

    source = chunks[0].metadata["source"]

    # (простой дедуп) — проверяем, есть ли уже записи с таким source
    # PGVector внутри хранит metadata в jsonb, можно фильтровать через where.
    # Но API PGVector не всегда даёт прямой "get(where=...)" как Chroma,
    # поэтому делаем самый простой вариант: добавляем всё и контролируем дедуп на уровне app позже.
    # Если дедуп важен уже сейчас — скажи, сделаем правильный SQL-предикат.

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

    db.add_documents(
        documents=chunks,
        ids=ids,
    )

    print(f"✅ Документ добавлен в PGVector: {source}")
