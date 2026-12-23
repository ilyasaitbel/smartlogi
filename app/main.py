from fastapi import FastAPI

from app.core.exception_handlers import register_exception_handlers
from app.core.logging import setup_logging
from app.core.openapi import simplify_login_docs
from app.modules.clients.router import router as clients
from app.modules.colis.router import router as colis
from app.modules.destinataires.router import router as destinataires
from app.modules.livreurs.router import router as livreurs
from app.modules.zones.router import router as zones
from app.modules.utilisateurs.router import router as auth

setup_logging()
app = FastAPI(title="SmartLogi SDMS", version="1.0.0")
register_exception_handlers(app)
for router in (zones, clients, destinataires, livreurs, colis, auth):
    app.include_router(router)
simplify_login_docs(app)


@app.get("/")
def root():
    return {"message": "SmartLogi SDMS API"}
