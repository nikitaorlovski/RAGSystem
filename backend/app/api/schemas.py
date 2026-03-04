from pydantic import BaseModel


class AskRequest(BaseModel):
    question: str
    user_id: int
    username: str | None = None
    first_name: str | None = None
    last_name: str | None = None
