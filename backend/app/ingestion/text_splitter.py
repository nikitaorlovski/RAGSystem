from langchain_core.documents import Document


async def split_document(docs):
    """
    Universal semantic chunking for TXT documents:
    - split by empty lines (paragraphs)
    - merge small paragraphs
    - add context anchor to each chunk
    """

    chunks = []

    for doc in docs:
        text = doc.page_content
        source = doc.metadata.get("source")

        # Split by paragraphs
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

        buffer = ""
        for para in paragraphs:
            if len(buffer) + len(para) < 800:
                buffer += "\n\n" + para
            else:
                chunks.append(
                    Document(
                        page_content=f"ФРАГМЕНТ ДОКУМЕНТА:\n{buffer.strip()}",
                        metadata={"source": source},
                    )
                )
                buffer = para

        if buffer:
            chunks.append(
                Document(
                    page_content=f"ФРАГМЕНТ ДОКУМЕНТА:\n{buffer.strip()}",
                    metadata={"source": source},
                )
            )

    print(f"Split document into {len(chunks)} semantic chunks.")
    return chunks
