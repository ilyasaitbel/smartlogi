from io import BytesIO

import pytest
from PIL import Image

from app.core.config import settings
from app.modules.colis.repository import ColisRepository

PERSON = {"nom": "Test", "prenom": "Ilyas", "telephone": "0600000000", "adresse": "Adresse de test"}


def post(api, path, data):
    response = api.post(path, json=data)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def refs(api):
    zone = post(api, "/zones/", {"nom": "Marrakech", "code_postal": "40000"})["id"]
    other_zone = post(api, "/zones/", {"nom": "Agadir", "code_postal": "80000"})["id"]
    client = post(api, "/clients/", {**PERSON, "email": "client@example.org"})["id"]
    other_client = post(api, "/clients/", {**PERSON, "email": "other-client@example.org"})["id"]
    dest = post(api, "/destinataires/", {**PERSON, "email": "dest@example.org"})["id"]
    driver_data = {"nom": "Tazi", "prenom": "Meryem", "telephone": "0600000000", "vehicule": "Fourgon"}
    driver = post(api, "/livreurs/", {**driver_data, "id_zone": zone})["id"]
    wrong_driver = post(api, "/livreurs/", {**driver_data, "id_zone": other_zone})["id"]
    parcel = {"description": "Chaussures", "poids": "1.25", "villedestination": "Marrakech",
              "idzone": zone, "iddestinataire": dest, "idclientexpediteur": client}
    return zone, other_zone, client, other_client, dest, driver, wrong_driver, driver_data, parcel


def test_docs_and_zones_crud(api):
    assert api.get("/docs").status_code == 200
    openapi = api.get("/openapi.json").json()
    assert {x["name"] for x in openapi["paths"]["/zones/"]["get"]["parameters"]} == {"page", "size", "q", "sort"}
    rabat = post(api, "/zones/", {"nom": "Rabat", "code_postal": "10000"})
    tanger = post(api, "/zones/", {"nom": "Tanger", "code_postal": "90000"})
    path = f"/zones/{tanger['id']}"
    assert api.get(path).json() == tanger
    page = api.get("/zones/", params={"page": 1, "size": 1, "sort": "-nom"}).json()
    assert page["items"] == [tanger] and page["total"] == 2
    assert api.get("/zones/?q=10000").json()["items"] == [rabat]
    assert api.get("/zones/?q=TaNGer").json()["items"] == [tanger]
    assert api.get("/zones/?q=%25").json()["total"] == 0
    assert api.get("/zones/?sort=email").status_code == 422
    assert api.get("/zones/?page=0").status_code == 422
    assert api.post("/zones/", json={"nom": "Autre", "code_postal": "90000"}).status_code == 409
    assert api.put(path, json={"nom": "Tanger Nord", "code_postal": "90001"}).json()["nom"] == "Tanger Nord"
    assert api.delete(path).status_code == 204
    response = api.get(path)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.parametrize("path", ["/clients/", "/destinataires/"])
def test_person_crud(api, path):
    person = post(api, path, {**PERSON, "email": "person@example.org"})
    item = path + str(person["id"])
    assert api.get(item).json() == person
    assert api.get(path + "?q=person").json()["total"] == 1
    if path == "/clients/":
        assert api.post(path, json={**PERSON, "email": "person@example.org"}).status_code == 409
    assert api.put(item, json={**PERSON, "email": "new@example.org"}).status_code == 200
    assert api.delete(item).status_code == 204


def test_driver_and_reference_protection(api, refs):
    zone, other_zone, client, _, dest, driver, _, driver_data, data = refs
    parcel = post(api, "/colis/", data)
    pid = parcel["id"]
    driver_path = f"/livreurs/{driver}"
    assert api.get(driver_path).json()["id_zone"] == zone
    assert api.get("/livreurs/?q=Tazi").json()["total"] == 2
    assert api.delete(f"/zones/{zone}").status_code == 409
    assert api.delete(f"/zones/{other_zone}").status_code == 409  # just a linked driver
    assert api.delete(f"/clients/{client}").status_code == 409
    assert api.delete(f"/destinataires/{dest}").status_code == 409
    assert api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 200
    assert api.delete(driver_path).status_code == 409
    assert api.put(driver_path, json={**driver_data, "id_zone": other_zone}).status_code == 409
    assert api.delete(f"/colis/{pid}").status_code == 204
    assert api.get(f"/colis/{pid}/historique").status_code == 404
    assert api.put(driver_path, json={**driver_data, "id_zone": other_zone}).status_code == 200
    assert api.delete(driver_path).status_code == 204


def test_parcel_listing_validation_and_zone_change(api, refs):
    zone, other_zone, client, other_client, _, driver, wrong_driver, _, data = refs
    first = post(api, f"/clients/{client}/colis", {k: v for k, v in data.items() if k != "idclientexpediteur"})
    post(api, "/colis/", {**data, "idclientexpediteur": other_client, "description": "Livre"})
    pid = first["id"]
    assert first["statut"] == "CREE" and first["idlivreur"] is None
    assert api.post("/colis/", json={**data, "poids": "1.005"}).status_code == 422
    assert api.post("/colis/", json={**data, "poids": 0}).status_code == 422
    assert api.post("/colis/", json={**data, "iddestinataire": 999999999}).status_code == 404
    assert api.patch(f"/colis/{pid}", json={"statut": "LIVRE"}).status_code == 422
    assert api.patch(f"/colis/{pid}", json={"poids": None}).status_code == 422
    assert api.get(f"/clients/{client}/colis").json()["total"] == 1
    assert api.get("/colis/", params={"q": "chauss", "ville": "marr", "idzone": zone, "statut": "CREE"}).json()["items"] == [first]
    assert api.put(f"/colis/{pid}/affectation", json={"idlivreur": wrong_driver}).status_code == 422
    assert api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 200
    assert api.get(f"/livreurs/{driver}/colis", params={"priorite": "NORMALE"}).json()["total"] == 1
    assert api.patch(f"/colis/{pid}", json={"idzone": other_zone}).json()["idlivreur"] is None
    history = api.get(f"/colis/{pid}/historique").json()
    assert len(history) == 3 and "changement de zone" in history[-1]["commentaire"]
    assert api.get(f"/livreurs/{driver}/colis").json()["total"] == 0
    assert api.put(f"/colis/{pid}/affectation", json={"idlivreur": wrong_driver}).status_code == 200
    assert api.put(f"/colis/{pid}/affectation", json={"idlivreur": None}).status_code == 200
    assert len(api.get(f"/colis/{pid}/historique").json()) == 5


def test_parcel_full_lifecycle_and_proof_api(api, refs):
    _, _, _, _, _, driver, wrong_driver, _, data = refs
    item = post(api, "/colis/", data)
    pid = item["id"]
    parcel = f"/colis/{pid}"
    driver_parcel = f"/livreurs/{driver}/colis/{pid}"
    status = driver_parcel + "/statut"
    upload = driver_parcel + "/preuve"
    img = BytesIO()
    Image.new("RGB", (4, 4), "blue").save(img, "PNG")
    proof = {"fichier": ("proof.png", img.getvalue(), "image/png")}

    assert api.patch(status, json={"statut": "COLLECTE"}).status_code == 403
    assert api.put(parcel + "/affectation", json={"idlivreur": driver}).status_code == 200
    assert api.put(upload, files=proof).status_code == 409
    assert api.patch(status, json={"statut": "EN_STOCK"}).status_code == 409
    assert api.patch(f"/livreurs/{wrong_driver}/colis/{pid}/statut", json={"statut": "COLLECTE"}).status_code == 403
    for next_state in ("COLLECTE", "EN_STOCK", "EN_TRANSIT"):
        response = api.patch(status, json={"statut": next_state, "commentaire": "Contrôle interne"})
        assert response.status_code == 200, response.text
        assert response.json()["statut"] == next_state
    assert api.put(parcel + "/affectation", json={"idlivreur": None}).status_code == 409
    assert api.patch(parcel, json={"description": "Interdit"}).status_code == 409
    assert api.patch(parcel, json={"priorite": "HAUTE"}).status_code == 200
    assert api.delete(parcel).status_code == 409
    assert api.patch(status, json={"statut": "LIVRE"}).status_code == 422
    assert api.put(upload, files={"fichier": ("fake.png", b"not png", "image/png")}).status_code == 422
    assert api.put(upload, files={"fichier": ("large.png", b"x" * (5 * 1024 * 1024 + 1), "image/png")}).status_code == 422
    assert api.put(upload, files=proof).json()["preuve_deposee"] is True
    old = set(settings.PROOF_DIR.iterdir())
    assert len(old) == 1
    assert api.put(upload, files=proof).status_code == 200
    new = set(settings.PROOF_DIR.iterdir())
    assert len(new) == 1 and new != old
    assert api.patch(status, json={"statut": "LIVRE"}).json()["statut"] == "LIVRE"
    assert api.patch(parcel, json={"priorite": "BASSE"}).status_code == 409
    manager = api.get(parcel + "/historique").json()
    assert [x["statut"] for x in manager] == ["CREE", "CREE", "COLLECTE", "EN_STOCK", "EN_TRANSIT", "LIVRE"]
    tracking = api.get("/colis/suivi/" + item["numerosuivi"]).json()
    assert tracking["statut"] == "LIVRE" and len(tracking["historique"]) == 6
    assert all("commentaire" not in event for event in tracking["historique"])
    assert api.get("/colis/suivi/UNKNOWN").status_code == 404


def test_assignment_rollback_if_history_write_fails(api, refs, monkeypatch):
    _, _, _, _, _, driver, _, _, data = refs
    pid = post(api, "/colis/", data)["id"]

    def invalid_event(self, colis, commentaire):
        from app.modules.colis.models import HistoriqueLivraison
        self.db.add(HistoriqueLivraison(idcolis=colis.id, statut=None))

    monkeypatch.setattr(ColisRepository, "add_event", invalid_event)
    assert api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 409
    assert api.get(f"/colis/{pid}").json()["idlivreur"] is None
    assert len(api.get(f"/colis/{pid}/historique").json()) == 1


@pytest.mark.parametrize("kind,mime", [("JPEG", "image/jpeg"), ("PDF", "application/pdf")])
def test_other_documented_proof_formats(api, refs, kind, mime):
    _, _, _, _, _, driver, _, _, data = refs
    pid = post(api, "/colis/", data)["id"]
    endpoint = f"/livreurs/{driver}/colis/{pid}"
    assert api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 200
    for status in ("COLLECTE", "EN_STOCK", "EN_TRANSIT"):
        assert api.patch(endpoint + "/statut", json={"statut": status}).status_code == 200
    content = BytesIO()
    if kind == "PDF":
        from pypdf import PdfWriter
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.write(content)
    else:
        Image.new("RGB", (4, 4), "blue").save(content, "JPEG")
    response = api.put(endpoint + "/preuve", files={"fichier": ("preuve", content.getvalue(), mime)})
    assert response.status_code == 200, response.text
    assert response.json()["preuve_deposee"] is True
