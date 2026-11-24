"""Service prêts : workflow DEMANDE -> EN_COURS -> (EN_RETARD) -> RENDU."""

from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.audit import journaliser
from app.models import (
    Exemplaire,
    Penalite,
    Pret,
    Reservation,
    Role,
    StatutExemplaire,
    StatutPret,
    StatutReservation,
    Utilisateur,
)
from app.services import regles
from app.services.erreurs import Interdit, NonTrouve
from app.services.regles import RegleMetierError

STATUTS_ACTIFS = (StatutPret.DEMANDE, StatutPret.EN_COURS, StatutPret.EN_RETARD)


def est_personnel(utilisateur: Utilisateur) -> bool:
    return utilisateur.role in (Role.ADMIN, Role.BIBLIOTHECAIRE)


# --- Lecture ----------------------------------------------------------------------


def obtenir_pret(db: Session, pret_id: int, acteur: Utilisateur) -> Pret:
    pret = db.get(Pret, pret_id)
    if pret is None:
        raise NonTrouve(f"Prêt {pret_id} introuvable")
    # [V04 corrigé] Un adhérent ne voit que ses propres prêts. On répond 404 (et non 403)
    # pour ne pas révéler l'existence du prêt d'un autre adhérent.
    if not est_personnel(acteur) and pret.adherent_id != acteur.id:
        raise NonTrouve(f"Prêt {pret_id} introuvable")
    return pret


def lister_prets(
    db: Session, acteur: Utilisateur, statut: StatutPret | None = None, adherent_id: int | None = None
) -> list[Pret]:
    requete = select(Pret).order_by(Pret.id.desc())
    if not est_personnel(acteur):
        requete = requete.where(Pret.adherent_id == acteur.id)
    elif adherent_id is not None:
        requete = requete.where(Pret.adherent_id == adherent_id)
    if statut is not None:
        requete = requete.where(Pret.statut == statut)
    return list(db.scalars(requete.limit(500)))


# --- Contrôles des règles RM1 / RM2 / RM3 ------------------------------------------


def _controler_adherent(db: Session, adherent_id: int) -> Utilisateur:
    adherent = db.get(Utilisateur, adherent_id)
    if adherent is None or adherent.role != Role.ADHERENT or not adherent.actif:
        raise NonTrouve("Adhérent introuvable ou inactif")
    nb_actifs = db.scalar(
        select(func.count())
        .select_from(Pret)
        .where(Pret.adherent_id == adherent_id, Pret.statut.in_(STATUTS_ACTIFS))
    )
    a_retard = bool(
        db.scalar(
            select(func.count())
            .select_from(Pret)
            .where(Pret.adherent_id == adherent_id, Pret.statut == StatutPret.EN_RETARD)
        )
    )
    impayees = db.scalar(
        select(func.coalesce(func.sum(Penalite.montant), 0)).where(
            Penalite.adherent_id == adherent_id, Penalite.payee.is_(False)
        )
    )
    regles.verifier_droit_emprunt(nb_actifs, a_retard, float(impayees))
    return adherent


def _controler_exemplaire(db: Session, exemplaire_id: int) -> Exemplaire:
    exemplaire = db.get(Exemplaire, exemplaire_id)
    if exemplaire is None:
        raise NonTrouve(f"Exemplaire {exemplaire_id} introuvable")
    if exemplaire.statut != StatutExemplaire.DISPONIBLE:
        raise RegleMetierError("RM3", "Cet exemplaire n'est pas disponible.")
    deja_demande = db.scalar(
        select(Pret.id).where(
            Pret.exemplaire_id == exemplaire_id, Pret.statut == StatutPret.DEMANDE
        )
    )
    if deja_demande is not None:
        raise RegleMetierError("RM3", "Cet exemplaire fait déjà l'objet d'une demande.")
    return exemplaire


def _honorer_reservation(db: Session, livre_id: int, adherent_id: int) -> None:
    reservation = db.scalar(
        select(Reservation).where(
            Reservation.livre_id == livre_id,
            Reservation.adherent_id == adherent_id,
            Reservation.statut.in_((StatutReservation.EN_ATTENTE, StatutReservation.DISPONIBLE)),
        )
    )
    if reservation is not None:
        reservation.statut = StatutReservation.HONOREE


# --- Workflow -----------------------------------------------------------------------


def creer_pret(
    db: Session, acteur: Utilisateur, exemplaire_id: int, adherent_id: int | None
) -> Pret:
    """Un adhérent crée une DEMANDE ; le personnel crée directement un prêt EN_COURS."""
    if est_personnel(acteur):
        if adherent_id is None:
            raise RegleMetierError("VALIDATION", "adherent_id est obligatoire pour le personnel.")
    else:
        adherent_id = acteur.id
    _controler_adherent(db, adherent_id)
    exemplaire = _controler_exemplaire(db, exemplaire_id)

    pret = Pret(exemplaire_id=exemplaire.id, adherent_id=adherent_id, statut=StatutPret.DEMANDE)
    db.add(pret)
    db.flush()
    journaliser(db, "PRET_DEMANDE", acteur.id, f"pret:{pret.id}", f"exemplaire:{exemplaire.id}")
    db.commit()
    if est_personnel(acteur):
        pret = valider_pret(db, pret.id, acteur)
    return pret


def valider_pret(db: Session, pret_id: int, acteur: Utilisateur, jour: date | None = None) -> Pret:
    jour = jour or date.today()
    pret = db.get(Pret, pret_id)
    if pret is None:
        raise NonTrouve(f"Prêt {pret_id} introuvable")
    regles.verifier_transition_pret(pret.statut, StatutPret.EN_COURS)
    exemplaire = db.get(Exemplaire, pret.exemplaire_id)
    if exemplaire.statut != StatutExemplaire.DISPONIBLE:
        raise RegleMetierError("RM3", "Cet exemplaire n'est pas disponible.")

    # [Q02] Opération non atomique : le prêt est validé et enregistré avant
    # la mise à jour de l'exemplaire. Une panne entre les deux laisse un état incohérent.
    pret.statut = StatutPret.EN_COURS
    pret.date_debut = jour
    pret.date_echeance = regles.date_echeance(jour)
    db.commit()

    exemplaire.statut = StatutExemplaire.PRETE
    _honorer_reservation(db, exemplaire.livre_id, pret.adherent_id)
    journaliser(db, "PRET_VALIDATION", acteur.id, f"pret:{pret.id}")
    db.commit()
    return pret


def retourner_pret(db: Session, pret_id: int, acteur: Utilisateur, jour: date | None = None) -> Pret:
    jour = jour or date.today()
    pret = db.get(Pret, pret_id)
    if pret is None:
        raise NonTrouve(f"Prêt {pret_id} introuvable")
    regles.verifier_transition_pret(pret.statut, StatutPret.RENDU)

    pret.statut = StatutPret.RENDU
    pret.date_retour = jour
    db.commit()  # [Q02] commit intermédiaire

    exemplaire = db.get(Exemplaire, pret.exemplaire_id)
    exemplaire.statut = StatutExemplaire.DISPONIBLE
    montant = regles.calculer_penalite(pret.date_echeance, jour)
    if montant > 0:
        db.add(Penalite(pret_id=pret.id, adherent_id=pret.adherent_id, montant=montant))
    # La première réservation en attente sur ce livre devient DISPONIBLE (RM7).
    suivante = db.scalar(
        select(Reservation)
        .where(
            Reservation.livre_id == exemplaire.livre_id,
            Reservation.statut == StatutReservation.EN_ATTENTE,
        )
        .order_by(Reservation.cree_le, Reservation.id)
    )
    if suivante is not None:
        suivante.statut = StatutReservation.DISPONIBLE
    journaliser(db, "PRET_RETOUR", acteur.id, f"pret:{pret.id}", f"penalite:{montant}")
    db.commit()
    return pret


def prolonger_pret(db: Session, pret_id: int, acteur: Utilisateur) -> Pret:
    pret = db.get(Pret, pret_id)
    if pret is None:
        raise NonTrouve(f"Prêt {pret_id} introuvable")
    if not est_personnel(acteur) and pret.adherent_id != acteur.id:
        raise Interdit("Ce prêt ne vous appartient pas.")
    livre_id = pret.exemplaire.livre_id
    reserve_par_autre = (
        db.scalar(
            select(Reservation.id).where(
                Reservation.livre_id == livre_id,
                Reservation.adherent_id != pret.adherent_id,
                Reservation.statut.in_(
                    (StatutReservation.EN_ATTENTE, StatutReservation.DISPONIBLE)
                ),
            )
        )
        is not None
    )
    regles.verifier_prolongation(pret.statut, pret.prolongations, reserve_par_autre)
    pret.date_echeance = regles.date_echeance(pret.date_echeance)
    pret.prolongations += 1
    journaliser(db, "PRET_PROLONGATION", acteur.id, f"pret:{pret.id}")
    db.commit()
    return pret


def annuler_pret(db: Session, pret_id: int, acteur: Utilisateur) -> Pret:
    pret = db.get(Pret, pret_id)
    if pret is None:
        raise NonTrouve(f"Prêt {pret_id} introuvable")
    if not est_personnel(acteur) and pret.adherent_id != acteur.id:
        raise Interdit("Ce prêt ne vous appartient pas.")
    regles.verifier_transition_pret(pret.statut, StatutPret.ANNULE)
    pret.statut = StatutPret.ANNULE
    journaliser(db, "PRET_ANNULATION", acteur.id, f"pret:{pret.id}")
    db.commit()
    return pret


def marquer_retards(db: Session, acteur: Utilisateur, jour: date | None = None) -> int:
    """Passe EN_RETARD tous les prêts EN_COURS dont l'échéance est dépassée."""
    jour = jour or date.today()
    prets = db.scalars(
        select(Pret).where(Pret.statut == StatutPret.EN_COURS, Pret.date_echeance < jour)
    ).all()
    for pret in prets:
        regles.verifier_transition_pret(pret.statut, StatutPret.EN_RETARD)
        pret.statut = StatutPret.EN_RETARD
    journaliser(db, "PRETS_RETARDS", acteur.id, None, f"{len(prets)} prêt(s)")
    db.commit()
    return len(prets)
