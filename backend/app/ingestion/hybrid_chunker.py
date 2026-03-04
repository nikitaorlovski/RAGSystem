from transformers import AutoTokenizer
from docling.chunking import HybridChunker
from langchain_core.documents import Document


def extract_safe_metadata(chunk) -> dict:
    """
    Extract ONLY primitive metadata safe for ChromaDB.
    """
    meta = {}

    if hasattr(chunk, "meta") and isinstance(chunk.meta, dict):
        page = chunk.meta.get("page_no") or chunk.meta.get("page")
        if isinstance(page, int):
            meta["page"] = page

        section = chunk.meta.get("section")
        if isinstance(section, str):
            meta["section"] = section

    return meta


def hybrid_chunk_document(doc, source: str, max_tokens: int = 512):
    tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")

    chunker = HybridChunker(
        tokenizer=tokenizer,
        max_tokens=max_tokens,
        merge_peers=True,
    )

    documents = []

    for i, chunk in enumerate(chunker.chunk(dl_doc=doc)):
        text = chunker.contextualize(chunk)

        metadata = {
            "source": source,
            "doc_type": "pdf",
            "chunk_index": i,
        }

        metadata.update(extract_safe_metadata(chunk))

        documents.append(
            Document(
                page_content=text,
                metadata=metadata,
            )
        )

    return documents
