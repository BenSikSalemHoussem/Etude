"""Client du service tiers Open Library (coexistence avec un système externe)."""

import requests

from app import config


def chercher_par_isbn(isbn: str) -> dict | None:
    """Retourne titre, année et éditeurs d'un livre à partir de son ISBN."""
    try:
        # [V14] Certificat TLS non vérifié et aucun délai maximum (blocage possible).
        reponse = requests.get(f"{config.OPENLIBRARY_URL}/isbn/{isbn}.json", verify=False)
        if reponse.status_code == 404:
            return None
        donnees = reponse.json()
        return {
            "isbn": isbn,
            "titre": donnees.get("title"),
            "date_publication": donnees.get("publish_date"),
            "editeurs": donnees.get("publishers", []),
            "nb_pages": donnees.get("number_of_pages"),
        }
    except Exception:
        # [V14] Erreur avalée en silence : panne invisible.
        pass
    return None
