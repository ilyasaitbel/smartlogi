from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.colis.dependencies import get_colis_service
from app.modules.colis.service import ColisService

from .client_ia import ClientIA, GroqClientIA
from .schemas import QuestionChatbot, ReponseChatbot
from .service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot"])


def get_client_ia() -> ClientIA:
    # Les tests remplacent cette dépendance, sans appeler Groq.
    return GroqClientIA()


@router.post("/messages", response_model=ReponseChatbot)
def messages(
    demande: QuestionChatbot,
    colis_service: Annotated[ColisService, Depends(get_colis_service)],
    client_ia: Annotated[ClientIA, Depends(get_client_ia)],
):
    return ChatbotService(colis_service, client_ia).repondre(demande)
