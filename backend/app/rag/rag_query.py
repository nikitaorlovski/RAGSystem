from backend.app.ingestion.pg_vector_store import get_pgvector_store
from backend.app.core.config import TOP_K

PROMPT_TEMPLATE = """
Ты — ассистент, который отвечает на вопросы
ТОЛЬКО на основе предоставленного контекста.

Контекст:
{context}

Вопрос:
{question}

Правила:
- Отвечай ТОЛЬКО на основе контекста выше
- Если ответа в контексте нет — честно скажи "Я не нашёл ответа в документах"
- Не выдумывай факты
- В конце ответа укажи источники в формате:
  Источники:
  - <source>

Ответ:
"""


async def query_rag(query_text: str):
    db = get_pgvector_store()

    docs = await db.asimilarity_search(query_text, k=TOP_K)

    context = "\n\n".join(
        f"[Источник: {doc.metadata.get('source_ref')}]\n{doc.page_content}"
        for doc in docs
    )

    prompt = PROMPT_TEMPLATE.format(
        context=context,
        question=query_text,
    )
    print(prompt)

    return prompt
