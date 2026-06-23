from backend.app.ingestion.pg_vector_store import hybrid_search
from backend.app.core.config import TOP_K

PROMPT_TEMPLATE = """
Ты — ассистент, который отвечает на вопросы
ТОЛЬКО на основе предоставленного контекста. Не используй форматирование со звездочками **. Внимательно смотри на пункты и не бери лишнего для ответа, если сомневаешься.

Контекст:
{context}

Вопрос:
{question}

Правила:
- Отвечай ТОЛЬКО на основе контекста выше
- Если ответа в контексте нет — честно скажи "Я не нашёл ответа в документах" и НЕ прилагай источники
- Не выдумывай факты
- В конце ответа укажи источники в формате:
  Источники:
  - <source>

Ответ:
"""


async def query_rag(query_text: str):
    docs = await hybrid_search(query_text, k=TOP_K)

    if docs:
        print(f"🔍 Hybrid Search Results (Top {len(docs)}):")
        for i, doc in enumerate(docs[:3]):
            print(f"   [{i+1}] RRF={doc.metadata.get('_rrf_score', 0):.4f} | Vec={doc.metadata.get('_vector_rank', '-')} | FTS={doc.metadata.get('_fts_rank', '-')} | Src={doc.metadata.get('source_ref', 'N/A')}")

    context = "\n\n".join(
        f"[{doc.metadata.get('source_ref')}]\n{doc.page_content}"
        for doc in docs
    )

    prompt = PROMPT_TEMPLATE.format(
        context=context,
        question=query_text,
    )
    print(prompt)

    return prompt
