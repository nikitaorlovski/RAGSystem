from pathlib import Path
from docling.document_converter import DocumentConverter

from backend.app.ingestion.document_loader import load_document
from backend.app.ingestion.hybrid_chunker import hybrid_chunk_document
from backend.app.ingestion.table_pipeline import table_to_records
from backend.app.ingestion.text_splitter import split_document
from backend.app.ingestion.vector_store import add_to_vector_store


async def ingest_document(path: str):
    suffix = Path(path).suffix.lower()

    print(f"\n📥 Ingesting file: {path}")

    if suffix == ".txt":
        print("🧩 Pipeline: TXT → semantic text chunking")
        docs = await load_document(path)
        chunks = await split_document(docs)

    # PDF / DOCX — структурный ingestion
    elif suffix in {".pdf", ".docx"}:
        print("🧩 Pipeline: PDF/DOCX → Docling structural parsing")

        converter = DocumentConverter()
        result = converter.convert(path)
        doc = result.document

        text_chunks = []
        table_chunks = []

        # 1️⃣ TEXT
        print("   ✍ Processing text blocks with HybridChunker")
        text_chunks = hybrid_chunk_document(
            doc,
            source=Path(path).name,
        )

        # 2️⃣ TABLES
        print("   📊 Processing tables → records")
        for table in doc.tables:
            table_chunks.extend(table_to_records(table, source=Path(path).name))

        print(
            f"   ✅ Text chunks: {len(text_chunks)}, "
            f"Table records: {len(table_chunks)}"
        )

        chunks = text_chunks + table_chunks

    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    add_to_vector_store(chunks)
    return chunks
