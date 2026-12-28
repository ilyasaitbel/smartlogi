"""Stockage privé des preuves avec des noms créés côté serveur."""
from io import BytesIO
from dataclasses import dataclass
from sqlalchemy.orm import Session
from .models import PreuveLivraison
from pathlib import Path
from uuid import uuid4
import logging

from PIL import Image
from pypdf import PdfReader

from .exceptions import ColisInvalid

logger = logging.getLogger(__name__)
MAX_PROOF = 5 * 1024 * 1024
MIME_FORMATS = {"image/jpeg": ("JPEG", ".jpg"), "image/png": ("PNG", ".png"), "application/pdf": ("PDF", ".pdf")}


def validate_proof(file, mime, max_proof=MAX_PROOF):
    data = file.read(max_proof + 1)
    if not 0 < len(data) <= max_proof:
        raise ColisInvalid(f"Preuve vide ou supérieure à {max_proof // (1024 * 1024)} Mo.")
    if mime not in MIME_FORMATS:
        raise ColisInvalid("Formats acceptés : JPEG, PNG ou PDF.")
    kind, suffix = MIME_FORMATS[mime]
    try:
        if kind == "PDF":
            if not data.startswith(b"%PDF-") or not len(PdfReader(BytesIO(data), strict=True).pages):
                raise ValueError
        else:
            with Image.open(BytesIO(data), formats=(kind,)) as image:
                if image.width * image.height > 25_000_000:
                    raise ValueError
                image.verify()
    except Exception as exc:
        raise ColisInvalid("Le contenu ne correspond pas à un JPEG, PNG ou PDF valide.") from exc

    return data, suffix


class ProofStorage:
    transactional = False

    def __init__(self, directory: Path):
        self.directory = directory

    def store(self, file, mime):
        data, suffix = validate_proof(file, mime)
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        name = f"{uuid4().hex}{suffix}"
        target = self.directory / name
        # La base ne pointe vers ce fichier qu’après validation de la transaction.
        try:
            with target.open("xb") as output:
                output.write(data)
        except FileExistsError:
            raise
        except OSError:
            self.discard(name)
            raise
        return name

    def get(self, name):
        # Un nom de preuve en base ne doit jamais permettre de sortir du dossier prive.
        if not name or Path(name).name != name:
            return None
        path = self.directory / name
        if not path.is_file() or path.is_symlink():
            return None
        return path

    def discard(self, name):
        if not name or Path(name).name != name:
            return
        try:
            (self.directory / name).unlink(missing_ok=True)
        except OSError:
            logger.warning("Impossible de supprimer un fichier de preuve obsolète.")


@dataclass(frozen=True)
class ProofDocument:
    name: str
    mime: str
    data: bytes


class DatabaseProofStorage:
    # Les modifications suivent la même transaction que le colis.
    transactional = True

    def __init__(self, db: Session):
        self.db = db

    def store(self, file, mime):
        # Vercel limite la requête entière à 4,5 Mo (multipart inclus).
        data, suffix = validate_proof(file, mime, max_proof=4 * 1024 * 1024)
        name = f"{uuid4().hex}{suffix}"
        self.db.add(PreuveLivraison(nom=name, mime=mime, contenu=data))
        return name

    def get(self, name):
        proof = self.db.get(PreuveLivraison, name) if name else None
        return ProofDocument(proof.nom, proof.mime, proof.contenu) if proof else None

    def discard(self, name):
        proof = self.db.get(PreuveLivraison, name) if name else None
        if proof:
            self.db.delete(proof)
