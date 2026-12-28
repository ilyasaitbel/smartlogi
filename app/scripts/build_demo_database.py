"""Fabriquer le fichier SQLite de démonstration livré avec le code."""
from pathlib import Path
from secrets import token_urlsafe
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.database import Base
from app.scripts.seed_demo import seed_demo


def main():
    target = Path(__file__).resolve().parents[1] / "demo" / "demo.sqlite3"
    target.parent.mkdir(exist_ok=True)
    # Ne jamais remplacer une base existante, même fictive.
    if target.exists():
        raise SystemExit("Le fichier existe. Déplacer l'ancien fichier avant de le régénérer.")
    engine = create_engine(f"sqlite:///{target.as_posix()}")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            print(seed_demo(db, token_urlsafe(32)))
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
