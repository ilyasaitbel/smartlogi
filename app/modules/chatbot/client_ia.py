import logging
from abc import ABC, abstractmethod

import httpx

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableException

logger = logging.getLogger(__name__)
URL = "https://api.groq.com/openai/v1/chat/completions"


class ClientIA(ABC):
    @abstractmethod
    def envoyer(self, messages: list[dict]) -> str:
        pass


class GroqClientIA(ClientIA):
    def envoyer(self, messages: list[dict]) -> str:
        # Sans clé, seule la fonctionnalité chatbot est indisponible.
        if not settings.GROQ_API_KEY:
            logger.error("Groq : clé API manquante")
            raise ServiceUnavailableException("Service IA temporairement indisponible.")

        try:
            response = httpx.post(
                URL,
                headers={"Authorization": f"Bearer {settings.GROQ_API_KEY}"},
                json={"model": settings.GROQ_MODEL, "messages": messages},
                timeout=settings.GROQ_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            contenu = response.json()["choices"][0]["message"]["content"]
            if not isinstance(contenu, str) or not contenu.strip():
                raise ValueError("Réponse vide")
            return contenu.strip()
        except httpx.TimeoutException:
            logger.error("Groq : délai dépassé")
        except httpx.HTTPStatusError as erreur:
            logger.error("Groq : erreur HTTP %s", erreur.response.status_code)
        except httpx.HTTPError:
            logger.error("Groq : erreur réseau")
        except (ValueError, KeyError, IndexError, TypeError):
            logger.error("Groq : réponse invalide")

        # Même erreur publique pour toutes les pannes, sans exposer de secret.
        raise ServiceUnavailableException("Service IA temporairement indisponible.") from None
