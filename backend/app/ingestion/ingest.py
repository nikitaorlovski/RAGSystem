from pathlib import Path
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

from backend.app.ingestion.document_loader import load_document
from backend.app.ingestion.hybrid_chunker import hybrid_chunk_document
from backend.app.ingestion.table_pipeline import table_to_records
from backend.app.ingestion.text_splitter import split_document
from backend.app.ingestion.vector_store import add_to_vector_store


def ingest_document(path: str):
    suffix = Path(path).suffix.lower()

    print(f"\n📥 Ingesting file: {path}")

    # Обрабатываем .txt и .md файлы как текстовые
    if suffix in {".txt", ".md"}:
        print("🧩 Pipeline: TXT/MD → semantic text chunking")
        docs = load_document(path)
        chunks = split_document(docs)

    elif suffix in {".pdf", ".docx", ".html", ".pptx", ".xlsx", ".xls"}:
        print("🧩 Pipeline: PDF/DOCX/HTML/PPTX/Excel → Docling structural parsing")

        pdf_options = PdfPipelineOptions(do_ocr=False)
        converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_options)
            }
        )
        result = converter.convert(path)
        doc = result.document

        text_chunks = []
        table_chunks = []

        print("   ✍ Processing text blocks with HybridChunker")
        text_chunks = hybrid_chunk_document(doc, source=Path(path).name)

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
