from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.core.openapi import simplify_login_docs
from app.modules.chatbot.router import router as chatbot
from app.modules.clients.router import router as clients
from app.modules.colis.router import router_gestion, router_client, router_livreur, router_suivi
from app.modules.destinataires.router import router as destinataires
from app.modules.livreurs.router import router as livreurs
from app.modules.zones.router import router as zones
from app.modules.utilisateurs.dependencies import (
    get_client_proprietaire, get_gestionnaire, get_livreur_proprietaire, get_utilisateur_connecte,
)
from app.modules.utilisateurs.router import router as auth, comptes_router

setup_logging()
app = FastAPI(title="SmartLogi SDMS", version="1.0.0")
register_exception_handlers(app)

# L'interface locale peut communiquer avec l'API sans ouvrir les origines publiques.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5174", "http://localhost:5174"],
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

# Chaque router est inclus une seule fois, avec ses droits d'acces.
app.include_router(auth)
app.include_router(zones)
app.include_router(destinataires)
app.include_router(clients, dependencies=[Depends(get_gestionnaire)])
app.include_router(livreurs, dependencies=[Depends(get_gestionnaire)])
app.include_router(router_gestion, dependencies=[Depends(get_gestionnaire)])
app.include_router(router_client, dependencies=[Depends(get_client_proprietaire)])
app.include_router(router_livreur, dependencies=[Depends(get_livreur_proprietaire)])
app.include_router(router_suivi)
app.include_router(chatbot)
app.include_router(comptes_router, dependencies=[Depends(get_gestionnaire)])
simplify_login_docs(app)


@app.get("/", dependencies=[Depends(get_utilisateur_connecte)])
def root():
    return {"message": "SmartLogi SDMS API"}
