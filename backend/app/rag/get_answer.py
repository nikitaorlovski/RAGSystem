import re
from langchain_mistralai.chat_models import ChatMistralAI
from backend.app.core.config import OLLAMA_LLM_MODEL
from backend.app.rag.rag_query import query_rag


async def get_answer_on_question(question: str):
    llm = ChatMistralAI(
        model=OLLAMA_LLM_MODEL,
        temperature=0,
    )

    prompt = await query_rag(question)
    response = await llm.ainvoke(prompt)
    content = response.content

    if "Я не нашёл ответа в документах" in content:
        content = re.sub(r'\n?\s*Источники:.*$', '', content, flags=re.DOTALL).strip()

    return content
