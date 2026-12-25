from datetime import datetime, timezone
import json

import pytest

from app.core.exceptions import ServiceUnavailableException
from app.modules.chatbot.client_ia import ClientIA
from app.modules.chatbot.router import get_client_ia
from app.modules.chatbot.service import construire_contexte
from app.modules.colis.schemas import TrackingResponse


class FauxClientIA(ClientIA):
    def __init__(self):
        self.messages = []
        self.en_panne = False

    def envoyer(self, messages):
        self.messages = messages
        if self.en_panne:
            raise ServiceUnavailableException("Service IA temporairement indisponible.")
        return "Réponse de test."


@pytest.fixture
def faux(api):
    client = FauxClientIA()
    api.app.dependency_overrides[get_client_ia] = lambda: client
    return client


def test_question_generale(api, faux):
    response = api.post("/chatbot/messages", json={"question": "Que veut dire EN_STOCK ?"})
    assert response.status_code == 200
    assert response.json() == {"reponse": "Réponse de test."}
    assert [m["role"] for m in faux.messages] == ["system", "user"]


def test_contexte_public():
    date = datetime(2026, 12, 25, tzinfo=timezone.utc)
    suivi = TrackingResponse(
        numerosuivi="SL-TEST", statut="EN_STOCK", priorite="NORMALE",
        villedestination="Marrakech", datecreation=date,
        etapes=[{"statut": "EN_STOCK", "date": date}],
        commentaire="secret", adresse="adresse privée",
    )
    contexte = json.loads(construire_contexte(suivi))
    assert set(contexte) == {"numero_suivi", "statut", "priorite", "ville", "date_creation", "etapes"}
    assert contexte["numero_suivi"] == "SL-TEST"
    assert contexte["statut"] == "EN_STOCK"
    assert contexte["ville"] == "Marrakech"
    assert set(contexte["etapes"][0]) == {"statut", "date"}
    assert "secret" not in json.dumps(contexte)
    assert "adresse" not in json.dumps(contexte)


def test_numero_inconnu(api, faux):
    response = api.post("/chatbot/messages", json={"question": "Où est mon colis ?", "numero_suivi": "INCONNU"})
    assert response.status_code == 404
    assert faux.messages == []


@pytest.mark.parametrize("question", ["", " ", "a", "a" * 501])
def test_question_invalide(api, faux, question):
    assert api.post("/chatbot/messages", json={"question": question}).status_code == 422
    assert faux.messages == []


def test_panne_chatbot(api, faux):
    faux.en_panne = True
    response = api.post("/chatbot/messages", json={"question": "Où est mon colis ?"})
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "service_unavailable"
    assert api.get("/suivi/INCONNU").status_code == 404
