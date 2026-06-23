from langchain_core.documents import Document
import re


def split_document(docs, max_chunk_size=1000, min_chunk_size=200):
    """
    Universal semantic chunking for TXT and MD documents:
    - split by empty lines (paragraphs)
    - merge small paragraphs
    - add context anchor to each chunk
    - add a parameter for controlling the max size of chunks
    """

    chunks = []

    for doc in docs:
        text = doc.page_content
        source = doc.metadata.get("source")

        # Обработка Markdown разметки, например, выделение заголовков
        # Можно использовать re.split для улучшенного разделения по заголовкам или абзацам
        paragraphs = [p.strip() for p in re.split(r"\n\n+", text) if p.strip()]

        buffer = ""
        for para in paragraphs:
            if len(buffer) + len(para) <= max_chunk_size:
                buffer += "\n\n" + para
            else:
                chunks.append(
                    Document(
                        page_content=f"ФРАГМЕНТ ДОКУМЕНТА:\n{buffer.strip()}",
                        metadata={"source": source},
                    )
                )
                buffer = para

        if buffer:  # Добавляем последний фрагмент
            chunks.append(
                Document(
                    page_content=f"ФРАГМЕНТ ДОКУМЕНТА:\n{buffer.strip()}",
                    metadata={"source": source},
                )
            )

    print(f"Split document into {len(chunks)} semantic chunks.")
    return chunks
