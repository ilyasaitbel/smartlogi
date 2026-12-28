from pathlib import Path
import json

from app.core.config import settings
from app.modules.colis.schemas import TrackingResponse
from app.modules.colis.service import ColisService

from .client_ia import ClientIA
from .schemas import QuestionChatbot, ReponseChatbot


def lire_prompt() -> str:
    return (Path(__file__).parent / "prompt_systeme.txt").read_text(encoding="utf-8")


def construire_contexte(suivi: TrackingResponse) -> str:
    # Liste explicite des champs publics : jamais de nom, adresse ou commentaire.
    donnees = {
        "numero_suivi": suivi.numerosuivi,
        "statut": suivi.statut.value,
        "priorite": suivi.priorite.value,
        "ville": suivi.villedestination,
        "date_creation": suivi.datecreation.isoformat(),
        "etapes": [
            {"statut": etape.statut.value, "date": etape.date.isoformat()}
            for etape in suivi.etapes
        ],
    }
    return json.dumps(donnees, ensure_ascii=False)


class ChatbotService:
    def __init__(self, colis_service: ColisService, client_ia: ClientIA):
        self.colis_service = colis_service
        self.client_ia = client_ia

    def repondre(self, demande: QuestionChatbot) -> ReponseChatbot:
        if settings.DEMO_READ_ONLY:
            # Ce mode ne sollicite aucun fournisseur IA, et l'annonce clairement.
            if not demande.numero_suivi:
                return ReponseChatbot(reponse="[Mode démo sans IA] Indiquez un numéro de suivi pour consulter un colis fictif.")
            suivi = self.colis_service.track(demande.numero_suivi)
            labels = {"CREE": "créé", "COLLECTE": "collecté", "EN_STOCK": "en stock",
                      "EN_TRANSIT": "en transit", "LIVRE": "livré"}
            return ReponseChatbot(reponse=(
                f"[Mode démo sans IA] Le colis {suivi.numerosuivi} est {labels[suivi.statut.value]}. "
                f"Destination : {suivi.villedestination}. Consultez son historique dans le suivi."
            ))
        messages = [{"role": "system", "content": lire_prompt()}]

        # La base reste sous le contrôle du backend ; un numéro inconnu donne 404.
        if demande.numero_suivi:
            suivi = self.colis_service.track(demande.numero_suivi)
            messages.append({
                "role": "system",
                "content": "Données publiques du colis : " + construire_contexte(suivi),
            })

        messages.append({"role": "user", "content": demande.question})
        return ReponseChatbot(reponse=self.client_ia.envoyer(messages))
