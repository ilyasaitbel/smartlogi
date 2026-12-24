from abc import abstractmethod

from app.core.crud import CrudContract


class LivreurService(CrudContract):
    """Contrat du service Livreur."""

    @abstractmethod
    def count_colis_non_livres(self, livreur_id: int) -> int: ...
