from fastapi import APIRouter, Depends

from backend.app.rag.get_answer import get_answer_on_question
from backend.app.api.deps import get_current_user_from_ask
from backend.app.db.models import User
from backend.app.api.schemas import AskRequest

router = APIRouter(prefix="/ask")


@router.post("/")
async def ask_question(
    data: AskRequest,
    user: User = Depends(get_current_user_from_ask),
):
    answer = await get_answer_on_question(data.question)
    return {"answer": answer}
