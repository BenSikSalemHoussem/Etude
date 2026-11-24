"""Service utilisateurs : connexion, inscription, gestion des comptes et des rôles."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config
from app.audit import journaliser
from app.models import Role, Utilisateur
from app.schemas import InscriptionAdherent, UtilisateurCreation, UtilisateurMaj
from app.securite import hacher_mot_de_passe, verifier_mot_de_passe
from app.services.erreurs import NonTrouve
from app.services.regles import RegleMetierError


class EchecConnexion(Exception):
    pass


def authentifier(db: Session, email: str, mot_de_passe: str, ip: str | None = None) -> Utilisateur:
    utilisateur = db.scalar(select(Utilisateur).where(Utilisateur.email == email.lower()))
    # [V08] Aucune limite de tentatives : force brute possible.
    # [V13] Les échecs de connexion ne sont pas journalisés.
    if utilisateur is None or not verifier_mot_de_passe(mot_de_passe, utilisateur.mot_de_passe_hash):
        raise EchecConnexion("Identifiants invalides")
    if not utilisateur.actif:
        raise EchecConnexion("Identifiants invalides")
    journaliser(db, "CONNEXION_REUSSIE", utilisateur.id, f"utilisateur:{utilisateur.id}", ip=ip)
    db.commit()
    return utilisateur


def _verifier_email_libre(db: Session, email: str) -> None:
    if db.scalar(select(Utilisateur.id).where(Utilisateur.email == email.lower())) is not None:
        raise RegleMetierError("UNICITE", "Un compte existe déjà avec cet e-mail.")


def inscrire(db: Session, donnees: InscriptionAdherent) -> Utilisateur:
    _verifier_email_libre(db, donnees.email)
    utilisateur = Utilisateur(
        email=donnees.email.lower(),
        nom=donnees.nom,
        mot_de_passe_hash=hacher_mot_de_passe(donnees.mot_de_passe),
        role=Role.ADHERENT,  # [V15 corrigé] rôle imposé côté serveur
    )
    db.add(utilisateur)
    db.flush()
    journaliser(db, "INSCRIPTION", utilisateur.id, f"utilisateur:{utilisateur.id}")
    db.commit()
    return utilisateur


def creer_utilisateur(db: Session, donnees: UtilisateurCreation, acteur: Utilisateur) -> Utilisateur:
    _verifier_email_libre(db, donnees.email)
    utilisateur = Utilisateur(
        email=donnees.email.lower(),
        nom=donnees.nom,
        mot_de_passe_hash=hacher_mot_de_passe(donnees.mot_de_passe),
        role=donnees.role,
    )
    db.add(utilisateur)
    db.flush()
    journaliser(db, "UTILISATEUR_CREATION", acteur.id, f"utilisateur:{utilisateur.id}", donnees.role.value)
    db.commit()
    return utilisateur


def lister_utilisateurs(db: Session, role: Role | None = None) -> list[Utilisateur]:
    requete = select(Utilisateur).order_by(Utilisateur.id)
    if role is not None:
        requete = requete.where(Utilisateur.role == role)
    return list(db.scalars(requete))


def obtenir_utilisateur(db: Session, utilisateur_id: int) -> Utilisateur:
    utilisateur = db.get(Utilisateur, utilisateur_id)
    if utilisateur is None:
        raise NonTrouve("Utilisateur introuvable")
    return utilisateur


def _dernier_admin(db: Session, utilisateur: Utilisateur) -> bool:
    admins = db.scalars(
        select(Utilisateur.id).where(Utilisateur.role == Role.ADMIN, Utilisateur.actif.is_(True))
    ).all()
    return utilisateur.role == Role.ADMIN and len(admins) <= 1


def modifier_utilisateur(
    db: Session, utilisateur_id: int, donnees: UtilisateurMaj, acteur: Utilisateur
) -> Utilisateur:
    utilisateur = obtenir_utilisateur(db, utilisateur_id)
    champs = donnees.model_dump(exclude_unset=True)
    retire_admin = champs.get("role", Role.ADMIN) != Role.ADMIN or champs.get("actif") is False
    if retire_admin and _dernier_admin(db, utilisateur):
        raise RegleMetierError("RM9", "Impossible de retirer le dernier administrateur actif.")
    for cle, valeur in champs.items():
        setattr(utilisateur, cle, valeur)
    details = ", ".join(f"{k}={getattr(v, 'value', v)}" for k, v in champs.items())
    journaliser(db, "UTILISATEUR_MODIFICATION", acteur.id, f"utilisateur:{utilisateur_id}", details)
    db.commit()
    return utilisateur


def desactiver_utilisateur(db: Session, utilisateur_id: int, acteur: Utilisateur) -> None:
    modifier_utilisateur(db, utilisateur_id, UtilisateurMaj(actif=False), acteur)


def creer_admin_initial(db: Session) -> None:
    """Crée le compte administrateur au premier démarrage."""
    if db.scalar(select(Utilisateur.id).where(Utilisateur.role == Role.ADMIN)) is not None:
        return
    db.add(
        Utilisateur(
            email="admin@bibliotech.tn",
            nom="Administrateur",
            mot_de_passe_hash=hacher_mot_de_passe(config.ADMIN_DEFAULT_PASSWORD),
            role=Role.ADMIN,
        )
    )
    db.commit()
