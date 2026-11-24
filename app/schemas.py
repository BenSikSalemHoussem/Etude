"""Schémas d'entrée/sortie de l'API (validation Pydantic)."""

from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import (
    Role,
    StatutExemplaire,
    StatutPret,
    StatutReservation,
)


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Authentification / utilisateurs -----------------------------------------


class Connexion(BaseModel):
    email: EmailStr
    mot_de_passe: str


class Jeton(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: Role


class InscriptionAdherent(BaseModel):
    email: EmailStr
    nom: str = Field(min_length=2, max_length=120)
    mot_de_passe: str = Field(min_length=1, max_length=128)
    # [V15] Affectation de masse : le client peut choisir son propre rôle.
    role: Role = Role.ADHERENT


class UtilisateurCreation(BaseModel):
    email: EmailStr
    nom: str = Field(min_length=2, max_length=120)
    mot_de_passe: str = Field(min_length=8, max_length=128)
    role: Role


class UtilisateurMaj(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=120)
    role: Role | None = None
    actif: bool | None = None


class UtilisateurSortie(ORM):
    id: int
    email: str
    nom: str
    role: Role
    actif: bool


# --- Catalogue ---------------------------------------------------------------------


class CategorieEntree(BaseModel):
    nom: str = Field(min_length=2, max_length=80)


class CategorieSortie(ORM):
    id: int
    nom: str


class AuteurEntree(BaseModel):
    nom: str = Field(min_length=2, max_length=120)


class AuteurSortie(ORM):
    id: int
    nom: str


class LivreEntree(BaseModel):
    isbn: str
    titre: str = Field(min_length=1, max_length=255)
    annee: int | None = Field(default=None, ge=1400, le=2100)
    resume: str | None = Field(default=None, max_length=5000)
    categorie_id: int | None = None
    auteur_ids: list[int] = []


class LivreMaj(BaseModel):
    titre: str | None = Field(default=None, min_length=1, max_length=255)
    annee: int | None = Field(default=None, ge=1400, le=2100)
    resume: str | None = Field(default=None, max_length=5000)
    categorie_id: int | None = None
    auteur_ids: list[int] | None = None


class LivreSortie(ORM):
    id: int
    isbn: str
    titre: str
    annee: int | None
    resume: str | None = None
    categorie: CategorieSortie | None
    auteurs: list[AuteurSortie]
    nb_exemplaires: int = 0
    nb_disponibles: int = 0


class PageLivres(BaseModel):
    total: int
    page: int
    taille: int
    resultats: list[LivreSortie]


class ExemplaireEntree(BaseModel):
    livre_id: int
    code_barre: str = Field(min_length=3, max_length=40)


class ExemplaireMaj(BaseModel):
    statut: StatutExemplaire


class ExemplaireSortie(ORM):
    id: int
    livre_id: int
    code_barre: str
    statut: StatutExemplaire


# --- Prêts / réservations / pénalités -----------------------------------------


class PretEntree(BaseModel):
    exemplaire_id: int
    adherent_id: int | None = None  # rempli par le personnel ; ignoré pour un adhérent


class PretSortie(ORM):
    id: int
    exemplaire_id: int
    adherent_id: int
    statut: StatutPret
    date_demande: datetime
    date_debut: date | None
    date_echeance: date | None
    date_retour: date | None
    prolongations: int


class ReservationEntree(BaseModel):
    livre_id: int


class ReservationSortie(ORM):
    id: int
    livre_id: int
    adherent_id: int
    statut: StatutReservation
    cree_le: datetime


class PenaliteSortie(ORM):
    id: int
    pret_id: int
    adherent_id: int
    montant: float
    payee: bool


class AuditSortie(ORM):
    id: int
    utilisateur_id: int | None
    action: str
    cible: str | None
    details: str | None
    ip: str | None
    horodatage: datetime
