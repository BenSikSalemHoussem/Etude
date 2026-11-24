"""Service catalogue : livres, catégories, auteurs, exemplaires, recherche."""

from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.audit import journaliser
from app.models import (
    Auteur,
    Categorie,
    Exemplaire,
    Livre,
    Pret,
    StatutExemplaire,
    StatutPret,
    Utilisateur,
)
from app.schemas import LivreEntree, LivreMaj
from app.services.erreurs import NonTrouve
from app.services.regles import RegleMetierError, isbn13_valide

STATUTS_PRET_ACTIFS = (StatutPret.DEMANDE, StatutPret.EN_COURS, StatutPret.EN_RETARD)


# --- Recherche (entité à fort volume) ---------------------------------------------


def rechercher_livres(
    db: Session, q: str | None, categorie_id: int | None, page: int, taille: int
) -> tuple[int, list[dict]]:
    """Recherche par titre ou ISBN, filtre par catégorie, pagination."""
    conditions = ["1=1"]
    if q:
        # [V01] Injection SQL : le texte saisi est collé dans la requête.
        conditions.append(f"lower(titre || ' ' || isbn) LIKE lower('%{q}%')")
    if categorie_id is not None:
        conditions.append(f"categorie_id = {int(categorie_id)}")
    where = " AND ".join(conditions)

    selection = f"SELECT id, isbn, titre, annee FROM livres WHERE {where}\n"
    total = db.execute(text(f"SELECT count(*) FROM ({selection}) AS t")).scalar_one()
    lignes = db.execute(
        text(
            f"{selection}ORDER BY titre LIMIT {int(taille)} OFFSET {int((page - 1) * taille)}"
        )
    ).all()

    resultats = []
    for ligne in lignes:
        # [Q01] Requêtes N+1 : 4 requêtes supplémentaires par livre affiché.
        livre = db.get(Livre, ligne.id)
        resultats.append(
            {
                "id": ligne.id,
                "isbn": ligne.isbn,
                "titre": ligne.titre,
                "annee": ligne.annee,
                "resume": None,
                "categorie": livre.categorie if livre else None,
                "auteurs": list(livre.auteurs) if livre else [],
                "nb_exemplaires": db.scalar(
                    select(func.count()).where(Exemplaire.livre_id == ligne.id)
                ),
                "nb_disponibles": db.scalar(
                    select(func.count()).where(
                        Exemplaire.livre_id == ligne.id,
                        Exemplaire.statut == StatutExemplaire.DISPONIBLE,
                    )
                ),
            }
        )
    return total, resultats


def vers_dict(db: Session, livre: Livre) -> dict:
    nb_total = sum(1 for _ in livre.exemplaires)
    nb_dispo = sum(1 for e in livre.exemplaires if e.statut == StatutExemplaire.DISPONIBLE)
    return {
        "id": livre.id,
        "isbn": livre.isbn,
        "titre": livre.titre,
        "annee": livre.annee,
        "resume": livre.resume,
        "categorie": livre.categorie,
        "auteurs": list(livre.auteurs),
        "nb_exemplaires": nb_total,
        "nb_disponibles": nb_dispo,
    }


# --- Livres (CRUD) ----------------------------------------------------------------


def obtenir_livre(db: Session, livre_id: int) -> Livre:
    livre = db.get(Livre, livre_id)
    if livre is None:
        raise NonTrouve(f"Livre {livre_id} introuvable")
    return livre


def _charger_auteurs(db: Session, ids: list[int]) -> list[Auteur]:
    auteurs = list(db.scalars(select(Auteur).where(Auteur.id.in_(ids)))) if ids else []
    if len(auteurs) != len(set(ids)):
        raise NonTrouve("Auteur introuvable")
    return auteurs


def _verifier_categorie(db: Session, categorie_id: int | None) -> None:
    if categorie_id is not None and db.get(Categorie, categorie_id) is None:
        raise NonTrouve(f"Catégorie {categorie_id} introuvable")


def creer_livre(db: Session, donnees: LivreEntree, acteur: Utilisateur) -> Livre:
    # RM6 : ISBN-13 valide et unique
    if not isbn13_valide(donnees.isbn):
        raise RegleMetierError("RM6", "ISBN-13 invalide (13 chiffres, préfixe 978/979, clé).")
    if db.scalar(select(Livre.id).where(Livre.isbn == donnees.isbn)) is not None:
        raise RegleMetierError("RM6", "Un livre avec cet ISBN existe déjà.")
    _verifier_categorie(db, donnees.categorie_id)
    livre = Livre(
        isbn=donnees.isbn,
        titre=donnees.titre,
        annee=donnees.annee,
        resume=donnees.resume,
        categorie_id=donnees.categorie_id,
        auteurs=_charger_auteurs(db, donnees.auteur_ids),
    )
    db.add(livre)
    db.flush()
    journaliser(db, "LIVRE_CREATION", acteur.id, f"livre:{livre.id}", donnees.isbn)
    db.commit()
    return livre


def modifier_livre(db: Session, livre_id: int, donnees: LivreMaj, acteur: Utilisateur) -> Livre:
    livre = obtenir_livre(db, livre_id)
    champs = donnees.model_dump(exclude_unset=True)
    if "categorie_id" in champs:
        _verifier_categorie(db, champs["categorie_id"])
    if "auteur_ids" in champs:
        livre.auteurs = _charger_auteurs(db, champs.pop("auteur_ids") or [])
    for cle, valeur in champs.items():
        setattr(livre, cle, valeur)
    journaliser(db, "LIVRE_MODIFICATION", acteur.id, f"livre:{livre.id}", ",".join(champs))
    db.commit()
    return livre


def supprimer_livre(db: Session, livre_id: int, acteur: Utilisateur) -> None:
    livre = obtenir_livre(db, livre_id)
    actifs = db.scalar(
        select(func.count())
        .select_from(Pret)
        .join(Exemplaire)
        .where(Exemplaire.livre_id == livre_id, Pret.statut.in_(STATUTS_PRET_ACTIFS))
    )
    if actifs:
        raise RegleMetierError("RM3", "Suppression impossible : des prêts sont en cours.")
    journaliser(db, "LIVRE_SUPPRESSION", acteur.id, f"livre:{livre.id}", livre.isbn)
    db.delete(livre)
    db.commit()


# --- Catégories / auteurs ----------------------------------------------------------


def creer_categorie(db: Session, nom: str, acteur: Utilisateur) -> Categorie:
    categorie = Categorie(nom=nom)
    db.add(categorie)
    try:
        db.flush()
    except IntegrityError as exc:
        db.rollback()
        raise RegleMetierError("UNICITE", "Cette catégorie existe déjà.") from exc
    journaliser(db, "CATEGORIE_CREATION", acteur.id, f"categorie:{categorie.id}", nom)
    db.commit()
    return categorie


def modifier_categorie(db: Session, categorie_id: int, nom: str, acteur: Utilisateur) -> Categorie:
    categorie = db.get(Categorie, categorie_id)
    if categorie is None:
        raise NonTrouve("Catégorie introuvable")
    categorie.nom = nom
    journaliser(db, "CATEGORIE_MODIFICATION", acteur.id, f"categorie:{categorie_id}", nom)
    db.commit()
    return categorie


def supprimer_categorie(db: Session, categorie_id: int, acteur: Utilisateur) -> None:
    categorie = db.get(Categorie, categorie_id)
    if categorie is None:
        raise NonTrouve("Catégorie introuvable")
    if categorie.livres:
        raise RegleMetierError("INTEGRITE", "Catégorie utilisée par des livres.")
    journaliser(db, "CATEGORIE_SUPPRESSION", acteur.id, f"categorie:{categorie_id}", categorie.nom)
    db.delete(categorie)
    db.commit()


def creer_auteur(db: Session, nom: str, acteur: Utilisateur) -> Auteur:
    auteur = Auteur(nom=nom)
    db.add(auteur)
    db.flush()
    journaliser(db, "AUTEUR_CREATION", acteur.id, f"auteur:{auteur.id}", nom)
    db.commit()
    return auteur


def modifier_auteur(db: Session, auteur_id: int, nom: str, acteur: Utilisateur) -> Auteur:
    auteur = db.get(Auteur, auteur_id)
    if auteur is None:
        raise NonTrouve("Auteur introuvable")
    auteur.nom = nom
    journaliser(db, "AUTEUR_MODIFICATION", acteur.id, f"auteur:{auteur_id}", nom)
    db.commit()
    return auteur


def supprimer_auteur(db: Session, auteur_id: int, acteur: Utilisateur) -> None:
    auteur = db.get(Auteur, auteur_id)
    if auteur is None:
        raise NonTrouve("Auteur introuvable")
    journaliser(db, "AUTEUR_SUPPRESSION", acteur.id, f"auteur:{auteur_id}", auteur.nom)
    db.delete(auteur)
    db.commit()


# --- Exemplaires ---------------------------------------------------------------------


def obtenir_exemplaire(db: Session, exemplaire_id: int) -> Exemplaire:
    exemplaire = db.get(Exemplaire, exemplaire_id)
    if exemplaire is None:
        raise NonTrouve(f"Exemplaire {exemplaire_id} introuvable")
    return exemplaire


def creer_exemplaire(db: Session, livre_id: int, code_barre: str, acteur: Utilisateur) -> Exemplaire:
    obtenir_livre(db, livre_id)
    if db.scalar(select(Exemplaire.id).where(Exemplaire.code_barre == code_barre)) is not None:
        raise RegleMetierError("UNICITE", "Code-barres déjà utilisé.")
    exemplaire = Exemplaire(livre_id=livre_id, code_barre=code_barre)
    db.add(exemplaire)
    db.flush()
    journaliser(db, "EXEMPLAIRE_CREATION", acteur.id, f"exemplaire:{exemplaire.id}", code_barre)
    db.commit()
    return exemplaire


def changer_statut_exemplaire(
    db: Session, exemplaire_id: int, statut: StatutExemplaire, acteur: Utilisateur
) -> Exemplaire:
    exemplaire = obtenir_exemplaire(db, exemplaire_id)
    if exemplaire.statut == StatutExemplaire.PRETE or statut == StatutExemplaire.PRETE:
        raise RegleMetierError("RM8", "Le statut PRETE est géré uniquement par les prêts.")
    exemplaire.statut = statut
    journaliser(db, "EXEMPLAIRE_STATUT", acteur.id, f"exemplaire:{exemplaire_id}", statut.value)
    db.commit()
    return exemplaire


def supprimer_exemplaire(db: Session, exemplaire_id: int, acteur: Utilisateur) -> None:
    exemplaire = obtenir_exemplaire(db, exemplaire_id)
    if exemplaire.statut == StatutExemplaire.PRETE:
        raise RegleMetierError("RM3", "Exemplaire actuellement prêté.")
    journaliser(db, "EXEMPLAIRE_SUPPRESSION", acteur.id, f"exemplaire:{exemplaire_id}")
    db.delete(exemplaire)
    db.commit()
