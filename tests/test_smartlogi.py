from io import BytesIO

import pytest
from PIL import Image

from app.core.config import settings
from app.modules.colis.repository import ColisRepository

PERSON = {"nom": "Test", "prenom": "Ilyas", "telephone": "0600000000", "adresse": "Adresse de test"}


def post(admin_api, path, data):
    response = admin_api.post(path, json=data)
    assert response.status_code == 201, response.text
    return response.json()


@pytest.fixture
def refs(admin_api):
    zone = post(admin_api, "/zones/", {"nom": "Marrakech", "code_postal": "40000"})["id"]
    other_zone = post(admin_api, "/zones/", {"nom": "Agadir", "code_postal": "80000"})["id"]
    client = post(admin_api, "/clients/", {**PERSON, "email": "client@example.org"})["id"]
    other_client = post(admin_api, "/clients/", {**PERSON, "email": "other-client@example.org"})["id"]
    dest = post(admin_api, "/destinataires/", {**PERSON, "email": "dest@example.org"})["id"]
    driver_data = {"nom": "Tazi", "prenom": "Meryem", "telephone": "0600000000", "vehicule": "Fourgon"}
    driver = post(admin_api, "/livreurs/", {**driver_data, "id_zone": zone})["id"]
    wrong_driver = post(admin_api, "/livreurs/", {**driver_data, "id_zone": other_zone})["id"]
    parcel = {"description": "Chaussures", "poids": "1.25", "villedestination": "Marrakech",
              "idzone": zone, "iddestinataire": dest, "idclientexpediteur": client}
    return zone, other_zone, client, other_client, dest, driver, wrong_driver, driver_data, parcel


def test_docs_and_zones_crud(admin_api):
    assert admin_api.get("/docs").status_code == 200
    openapi = admin_api.get("/openapi.json").json()
    assert {x["name"] for x in openapi["paths"]["/zones/"]["get"]["parameters"]} == {"page", "size", "q", "sort"}
    rabat = post(admin_api, "/zones/", {"nom": "Rabat", "code_postal": "10000"})
    tanger = post(admin_api, "/zones/", {"nom": "Tanger", "code_postal": "90000"})
    path = f"/zones/{tanger['id']}"
    assert admin_api.get(path).json() == tanger
    page = admin_api.get("/zones/", params={"page": 1, "size": 1, "sort": "-nom"}).json()
    assert page["items"] == [tanger] and page["total"] == 2
    assert admin_api.get("/zones/?q=10000").json()["items"] == [rabat]
    assert admin_api.get("/zones/?q=TaNGer").json()["items"] == [tanger]
    assert admin_api.get("/zones/?q=%25").json()["total"] == 0
    assert admin_api.get("/zones/?sort=email").status_code == 422
    assert admin_api.get("/zones/?page=0").status_code == 422
    assert admin_api.post("/zones/", json={"nom": "Autre", "code_postal": "90000"}).status_code == 409
    assert admin_api.put(path, json={"nom": "Tanger Nord", "code_postal": "90001"}).json()["nom"] == "Tanger Nord"
    assert admin_api.delete(path).status_code == 204
    response = admin_api.get(path)
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.parametrize("path", ["/clients/", "/destinataires/"])
def test_person_crud(admin_api, path):
    person = post(admin_api, path, {**PERSON, "email": "person@example.org"})
    item = path + str(person["id"])
    assert admin_api.get(item).json() == person
    assert admin_api.get(path + "?q=person").json()["total"] == 1
    if path == "/clients/":
        assert admin_api.post(path, json={**PERSON, "email": "person@example.org"}).status_code == 409
    assert admin_api.put(item, json={**PERSON, "email": "new@example.org"}).status_code == 200
    assert admin_api.delete(item).status_code == 204


def test_driver_and_reference_protection(admin_api, refs):
    zone, other_zone, client, _, dest, driver, _, driver_data, data = refs
    parcel = post(admin_api, "/colis/", data)
    pid = parcel["id"]
    driver_path = f"/livreurs/{driver}"
    assert admin_api.get(driver_path).json()["id_zone"] == zone
    assert admin_api.get("/livreurs/?q=Tazi").json()["total"] == 2
    assert admin_api.delete(f"/zones/{zone}").status_code == 409
    assert admin_api.delete(f"/zones/{other_zone}").status_code == 409  # just a linked driver
    assert admin_api.delete(f"/clients/{client}").status_code == 409
    assert admin_api.delete(f"/destinataires/{dest}").status_code == 409
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 200
    assert admin_api.delete(driver_path).status_code == 409
    assert admin_api.put(driver_path, json={**driver_data, "id_zone": other_zone}).status_code == 409
    assert admin_api.delete(f"/colis/{pid}").status_code == 204
    assert admin_api.get(f"/colis/{pid}/historique").status_code == 404
    assert admin_api.put(driver_path, json={**driver_data, "id_zone": other_zone}).status_code == 200
    assert admin_api.delete(driver_path).status_code == 204


def test_parcel_listing_validation_and_zone_change(admin_api, refs, role_headers):
    zone, other_zone, client, other_client, _, driver, wrong_driver, _, data = refs
    client_headers = role_headers("CLIENT", client)
    driver_headers = role_headers("LIVREUR", driver)
    response = admin_api.post(f"/clients/{client}/colis",
                              json={k: v for k, v in data.items() if k != "idclientexpediteur"},
                              headers=client_headers)
    assert response.status_code == 201, response.text
    first = response.json()
    post(admin_api, "/colis/", {**data, "idclientexpediteur": other_client, "description": "Livre"})
    pid = first["id"]
    assert first["statut"] == "CREE" and first["idlivreur"] is None
    assert admin_api.post("/colis/", json={**data, "poids": "1.005"}).status_code == 422
    assert admin_api.post("/colis/", json={**data, "poids": 0}).status_code == 422
    assert admin_api.post("/colis/", json={**data, "iddestinataire": 999999999}).status_code == 404
    assert admin_api.patch(f"/colis/{pid}", json={"statut": "LIVRE"}).status_code == 422
    assert admin_api.patch(f"/colis/{pid}", json={"poids": None}).status_code == 422
    assert admin_api.get(f"/clients/{client}/colis", headers=client_headers).json()["total"] == 1
    assert admin_api.get("/colis/", params={"q": "chauss", "ville": "marr", "idzone": zone, "statut": "CREE"}).json()["items"] == [first]
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": wrong_driver}).status_code == 422
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 200
    assert admin_api.get(f"/livreurs/{driver}/colis", params={"priorite": "NORMALE"}, headers=driver_headers).json()["total"] == 1
    assert admin_api.patch(f"/colis/{pid}", json={"idzone": other_zone}).json()["idlivreur"] is None
    history = admin_api.get(f"/colis/{pid}/historique").json()
    assert len(history) == 3 and "changement de zone" in history[-1]["commentaire"]
    assert admin_api.get(f"/livreurs/{driver}/colis", headers=driver_headers).json()["total"] == 0
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": wrong_driver}).status_code == 200
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": None}).status_code == 200
    assert len(admin_api.get(f"/colis/{pid}/historique").json()) == 5


def test_parcel_full_lifecycle_and_proof_api(admin_api, refs, role_headers):
    _, _, _, _, _, driver, wrong_driver, _, data = refs
    item = post(admin_api, "/colis/", data)
    pid = item["id"]
    parcel = f"/colis/{pid}"
    driver_headers = role_headers("LIVREUR", driver)
    driver_parcel = f"/livreurs/{driver}/colis/{pid}"
    status = driver_parcel + "/statut"
    upload = driver_parcel + "/preuve"
    img = BytesIO()
    Image.new("RGB", (4, 4), "blue").save(img, "PNG")
    proof = {"fichier": ("proof.png", img.getvalue(), "image/png")}

    assert admin_api.patch(status, headers=driver_headers, json={"statut": "COLLECTE"}).status_code == 403
    assert admin_api.put(parcel + "/affectation", json={"idlivreur": driver}).status_code == 200
    assert admin_api.put(upload, headers=driver_headers, files=proof).status_code == 409
    assert admin_api.patch(status, headers=driver_headers, json={"statut": "EN_STOCK"}).status_code == 409
    assert admin_api.patch(f"/livreurs/{wrong_driver}/colis/{pid}/statut", headers=driver_headers, json={"statut": "COLLECTE"}).status_code == 403
    for next_state in ("COLLECTE", "EN_STOCK", "EN_TRANSIT"):
        response = admin_api.patch(status, headers=driver_headers, json={"statut": next_state, "commentaire": "Contrôle interne"})
        assert response.status_code == 200, response.text
        assert response.json()["statut"] == next_state
    assert admin_api.put(parcel + "/affectation", json={"idlivreur": None}).status_code == 409
    assert admin_api.patch(parcel, json={"description": "Interdit"}).status_code == 409
    assert admin_api.patch(parcel, json={"priorite": "HAUTE"}).status_code == 200
    assert admin_api.delete(parcel).status_code == 409
    assert admin_api.patch(status, headers=driver_headers, json={"statut": "LIVRE"}).status_code == 422
    assert admin_api.put(upload, headers=driver_headers, files={"fichier": ("fake.png", b"not png", "image/png")}).status_code == 422
    assert admin_api.put(upload, headers=driver_headers, files={"fichier": ("large.png", b"x" * (5 * 1024 * 1024 + 1), "image/png")}).status_code == 422
    assert admin_api.put(upload, headers=driver_headers, files=proof).json()["preuve_deposee"] is True
    old = set(settings.PROOF_DIR.iterdir())
    assert len(old) == 1
    assert admin_api.put(upload, headers=driver_headers, files=proof).status_code == 200
    new = set(settings.PROOF_DIR.iterdir())
    assert len(new) == 1 and new != old
    assert admin_api.patch(status, headers=driver_headers, json={"statut": "LIVRE"}).json()["statut"] == "LIVRE"
    assert admin_api.patch(parcel, json={"priorite": "BASSE"}).status_code == 409
    manager = admin_api.get(parcel + "/historique").json()
    assert [x["statut"] for x in manager] == ["CREE", "CREE", "COLLECTE", "EN_STOCK", "EN_TRANSIT", "LIVRE"]
    tracking = admin_api.get("/suivi/" + item["numerosuivi"], headers={"Authorization": ""}).json()
    assert tracking["statut"] == "LIVRE" and len(tracking["etapes"]) == 6
    assert all(set(event) == {"statut", "date"} for event in tracking["etapes"])
    assert admin_api.get(parcel + "/preuve").status_code == 200
    assert admin_api.get(parcel + "/preuve", headers=driver_headers).status_code == 403
    assert admin_api.get("/suivi/UNKNOWN", headers={"Authorization": ""}).status_code == 404


def test_assignment_rollback_if_history_write_fails(admin_api, refs, monkeypatch):
    _, _, _, _, _, driver, _, _, data = refs
    pid = post(admin_api, "/colis/", data)["id"]

    def invalid_event(self, colis, commentaire):
        from app.modules.colis.models import HistoriqueLivraison
        self.db.add(HistoriqueLivraison(idcolis=colis.id, statut=None))

    monkeypatch.setattr(ColisRepository, "add_event", invalid_event)
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 409
    assert admin_api.get(f"/colis/{pid}").json()["idlivreur"] is None
    assert len(admin_api.get(f"/colis/{pid}/historique").json()) == 1


@pytest.mark.parametrize("kind,mime", [("JPEG", "image/jpeg"), ("PDF", "application/pdf")])
def test_other_documented_proof_formats(admin_api, refs, kind, mime, role_headers):
    _, _, _, _, _, driver, _, _, data = refs
    pid = post(admin_api, "/colis/", data)["id"]
    driver_headers = role_headers("LIVREUR", driver)
    endpoint = f"/livreurs/{driver}/colis/{pid}"
    assert admin_api.put(f"/colis/{pid}/affectation", json={"idlivreur": driver}).status_code == 200
    for status in ("COLLECTE", "EN_STOCK", "EN_TRANSIT"):
        assert admin_api.patch(endpoint + "/statut", headers=driver_headers, json={"statut": status}).status_code == 200
    content = BytesIO()
    if kind == "PDF":
        from pypdf import PdfWriter
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.write(content)
    else:
        Image.new("RGB", (4, 4), "blue").save(content, "JPEG")
    response = admin_api.put(endpoint + "/preuve", headers=driver_headers, files={"fichier": ("preuve", content.getvalue(), mime)})
    assert response.status_code == 200, response.text
    assert response.json()["preuve_deposee"] is True
