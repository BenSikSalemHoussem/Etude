"""Authentification, mots de passe, jetons et contrôle d'accès par rôle."""

import hashlib
from datetime import datetime, timedelta

import jwt
from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app import config
from app.database import get_db
from app.models import Role, Utilisateur

COOKIE_NAME = "access_token"


# --- Mots de passe ------------------------------------------------------------


def hacher_mot_de_passe(mot_de_passe: str) -> str:
    # [V06] MD5 sans sel : rapide à casser, deux mots de passe identiques ont le même hash.
    return hashlib.md5(mot_de_passe.encode()).hexdigest()


def verifier_mot_de_passe(mot_de_passe: str, hash_enregistre: str) -> bool:
    return hacher_mot_de_passe(mot_de_passe) == hash_enregistre


# --- Jetons JWT -----------------------------------------------------------------


def creer_jeton(utilisateur: Utilisateur) -> str:
    charge = {
        "sub": str(utilisateur.id),
        "role": utilisateur.role.value,
        "exp": datetime.utcnow() + timedelta(minutes=config.TOKEN_DURATION_MINUTES),
    }
    jeton = jwt.encode(charge, config.SECRET_KEY, algorithm=config.JWT_ALGORITHM)
    return jeton.decode() if isinstance(jeton, bytes) else jeton


def lire_jeton(jeton: str) -> dict:
    try:
        return jwt.decode(jeton, config.SECRET_KEY, algorithms=[config.JWT_ALGORITHM])
    except jwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Jeton invalide") from exc


def extraire_jeton(request: Request) -> str | None:
    entete = request.headers.get("Authorization", "")
    if entete.lower().startswith("bearer "):
        return entete[7:]
    return request.cookies.get(COOKIE_NAME)


# --- Dépendances FastAPI ------------------------------------------------------


def utilisateur_optionnel(request: Request, db: Session = Depends(get_db)) -> Utilisateur | None:
    jeton = extraire_jeton(request)
    if not jeton:
        return None
    try:
        charge = lire_jeton(jeton)
    except HTTPException:
        return None
    utilisateur = db.get(Utilisateur, int(charge["sub"]))
    if utilisateur is None or not utilisateur.actif:
        return None
    return utilisateur


def utilisateur_courant(
    utilisateur: Utilisateur | None = Depends(utilisateur_optionnel),
) -> Utilisateur:
    if utilisateur is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Authentification requise",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return utilisateur


def exiger_roles(*roles: Role):
    """Dépendance : l'utilisateur doit avoir l'un des rôles donnés."""

    def verifier(utilisateur: Utilisateur = Depends(utilisateur_courant)) -> Utilisateur:
        if utilisateur.role not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Accès refusé pour ce rôle")
        return utilisateur

    return verifier


personnel = exiger_roles(Role.ADMIN, Role.BIBLIOTHECAIRE)
admin_seulement = exiger_roles(Role.ADMIN)
