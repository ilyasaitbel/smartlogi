"""Remplir uniquement une base de démonstration dédiée."""
import argparse
import os
from datetime import datetime, timedelta
from decimal import Decimal
from io import BytesIO

from PIL import Image, ImageDraw
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.clients.models import ClientExpediteur
from app.modules.colis.models import Colis, HistoriqueLivraison, PreuveLivraison, PrioriteColis, StatutColis
from app.modules.destinataires.models import Destinataire
from app.modules.livreurs.models import Livreur
from app.modules.utilisateurs.models import RoleUtilisateur, Utilisateur
from app.modules.zones.models import Zone

# Toutes les identités, adresses et commandes sont fictives.
DEMO_EMAILS = ("gestionnaire.demo@example.com", "client.demo@example.com", "livreur.demo@example.com")
CITIES = (("Marrakech", "40000"), ("Casablanca", "20000"), ("Rabat", "10000"), ("Agadir", "80000"))
PERSONNES = (("Amine", "Demo"), ("Salma", "Exemple"), ("Yassine", "Fictif"), ("Nora", "Simulation"))
CONTENUS = ("Accessoires de bureau", "Textile", "Matériel informatique", "Livres", "Artisanat", "Articles de sport")
ETAPES = tuple(StatutColis)
TABLES = (Zone, ClientExpediteur, Destinataire, Livreur, Utilisateur, Colis, HistoriqueLivraison, PreuveLivraison)


def count(db, model):
    return db.scalar(select(func.count()).select_from(model))


def summary(db):
    return {model.__tablename__: count(db, model) for model in TABLES}


def demo_proof(reference):
    image = Image.new("RGB", (720, 420), "#f1f5f9")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 720, 84), fill="#0c3441")
    draw.text((32, 28), "SMARTLOGI - BON DE LIVRAISON", fill="white")
    draw.text((32, 122), f"Reference : {reference}", fill="#0c3441")
    draw.text((32, 172), "Colis remis au destinataire", fill="#0c3441")
    draw.text((32, 224), "DOCUMENT FICTIF - DEMONSTRATION", fill="#177f73")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def seed_demo(db: Session, password: str):
    # Un deuxième passage ne modifie pas le jeu déjà créé.
    # Une base non vide sans notre marqueur est toujours refusée.
    existing = summary(db)
    if any(existing.values()):
        marker = db.scalar(select(Utilisateur).where(Utilisateur.email == DEMO_EMAILS[0]))
        emails = set(db.scalars(select(Utilisateur.email)))
        if marker and marker.role == RoleUtilisateur.GESTIONNAIRE and emails == set(DEMO_EMAILS):
            return existing
        raise RuntimeError("La base n'est pas vide : utiliser une base de démonstration dédiée.")

    hashed = hash_password(password)
    zones, clients, drivers, recipients = [], [], [], []
    for i, ((city, postal), (first, last)) in enumerate(zip(CITIES, PERSONNES), 1):
        zone = Zone(nom=city, code_postal=postal)
        client = ClientExpediteur(nom=last, prenom=first, email=f"expediteur{i}.demo@example.com",
                                 telephone=f"000000000{i}", adresse=f"Adresse fictive, {city}")
        db.add_all([zone, client]); db.flush()
        driver = Livreur(nom="Demo", prenom=("Hassan", "Leila", "Omar", "Meryem")[i-1],
                         telephone=f"000000001{i}", vehicule=("Moto", "Fourgon", "Utilitaire", "Voiture")[i-1],
                         id_zone=zone.id)
        db.add(driver); db.flush()
        zones.append(zone); clients.append(client); drivers.append(driver)
        for j in range(2):
            recipient = Destinataire(nom="Fictif", prenom=("Sami", "Aya", "Rania", "Adam")[i-1],
                                    email=f"destinataire{i}{j}.demo@example.com", telephone=f"00000002{i}{j}",
                                    adresse=f"Rue de démonstration {j+1}, {city}")
            db.add(recipient); db.flush()
            recipients.append(recipient)
    db.add_all([
        Utilisateur(email=DEMO_EMAILS[0], mot_de_passe_hash=hashed, role=RoleUtilisateur.GESTIONNAIRE),
        Utilisateur(email=DEMO_EMAILS[1], mot_de_passe_hash=hashed, role=RoleUtilisateur.CLIENT,
                    id_client_expediteur=clients[0].id),
        Utilisateur(email=DEMO_EMAILS[2], mot_de_passe_hash=hashed, role=RoleUtilisateur.LIVREUR,
                    id_livreur=drivers[0].id),
    ])
    now = datetime.now().replace(hour=9, minute=0, second=0, microsecond=0)
    # Une distribution cohérente avec une activité logistique de plusieurs semaines.
    for i in range(36):
        city_index = i % len(zones)
        client_index = (i // 4) % len(clients)
        status_index = (i // 2) % len(ETAPES)
        created = now - timedelta(days=2 + i // 2, hours=i % 6)
        ref = f"SL-DEMO-{i+1:04d}"
        parcel = Colis(numerosuivi=ref, description=CONTENUS[i % len(CONTENUS)],
                       poids=Decimal((i % 12 + 1) * 25) / 10,
                       statut=ETAPES[status_index], priorite=tuple(PrioriteColis)[i % 3],
                       villedestination=CITIES[city_index][0], datecreation=created,
                       idclientexpediteur=clients[client_index].id,
                       iddestinataire=recipients[city_index*2 + i % 2].id,
                       idzone=zones[city_index].id,
                       idlivreur=drivers[city_index].id if status_index or i % 2 else None)
        if parcel.statut == StatutColis.LIVRE:
            name = f"demo-{i+1:04d}.png"
            db.add(PreuveLivraison(nom=name, mime="image/png", contenu=demo_proof(ref)))
            parcel.cheminpreuvelivraison = name
        db.add(parcel); db.flush()
        for stage in range(status_index+1):
            db.add(HistoriqueLivraison(idcolis=parcel.id, statut=ETAPES[stage],
                datechangement=created + timedelta(hours=stage * 6),
                commentaire=("Création du colis", "Collecte confirmée", "Réception au dépôt",
                             "Livreur en route", "Livraison confirmée")[stage]))
    db.commit()
    return summary(db)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--confirm-isolated-demo-db", action="store_true",
                        help="Confirme que DATABASE_URL pointe vers une base fictive exclusivement.")
    args = parser.parse_args()
    if not args.confirm_isolated_demo_db:
        parser.error("Confirmation d'une base fictive isolée obligatoire.")
    password = os.getenv("DEMO_PASSWORD")
    if not password:
        parser.error("Configurer DEMO_PASSWORD dans l'environnement, jamais dans Git.")
    with SessionLocal() as db:
        print(seed_demo(db, password))


if __name__ == "__main__":
    main()

