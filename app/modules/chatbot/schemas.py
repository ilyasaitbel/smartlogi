from typing import Annotated

from pydantic import BaseModel, StringConstraints

from app.core.schemas import RequestModel


class QuestionChatbot(RequestModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=500)]
    numero_suivi: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)] | None = None


class ReponseChatbot(BaseModel):
    reponse: str
