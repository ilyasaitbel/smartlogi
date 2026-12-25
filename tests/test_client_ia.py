import httpx
import pytest

from app.core.config import settings
from app.core.exceptions import ServiceUnavailableException
from app.modules.chatbot.client_ia import GroqClientIA


def test_client_groq_succes(monkeypatch):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "cle-factice")
    def post(url, **kwargs):
        assert kwargs["headers"]["Authorization"] == "Bearer cle-factice"
        assert kwargs["json"]["model"] == settings.GROQ_MODEL
        assert kwargs["json"]["messages"] == [{"role": "user", "content": "Bonjour"}]
        assert kwargs["timeout"] == settings.GROQ_TIMEOUT_SECONDS
        return httpx.Response(200, request=httpx.Request("POST", url),
                              json={"choices": [{"message": {"content": " Bonjour "}}]})

    monkeypatch.setattr(httpx, "post", post)
    assert GroqClientIA().envoyer([{"role": "user", "content": "Bonjour"}]) == "Bonjour"


@pytest.mark.parametrize("panne", ["cle", "timeout", "401", "429", "503", "reseau", "vide", "format", "json"])
def test_client_groq_pannes(monkeypatch, caplog, panne):
    monkeypatch.setattr(settings, "GROQ_API_KEY", "" if panne == "cle" else "cle-secrete-factice")

    def post(url, **kwargs):
        request = httpx.Request("POST", url)
        if panne == "cle":
            pytest.fail("Ne pas appeler Groq sans clé")
        if panne == "timeout":
            raise httpx.ReadTimeout("timeout")
        if panne == "reseau":
            raise httpx.ConnectError("offline")
        if panne.isdigit():
            return httpx.Response(int(panne), request=request)
        if panne == "json":
            return httpx.Response(200, request=request, text="not json")
        data = {"choices": [{"message": {"content": " "}}]} if panne == "vide" else {}
        return httpx.Response(200, request=request, json=data)

    monkeypatch.setattr(httpx, "post", post)
    with pytest.raises(ServiceUnavailableException, match="indisponible"):
        GroqClientIA().envoyer([])
    assert "cle-secrete-factice" not in caplog.text
    assert "Groq :" in caplog.text
