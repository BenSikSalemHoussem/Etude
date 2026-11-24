"""Configuration de l'application BiblioTech."""

import os

# Base de données : SQLite par défaut, PostgreSQL via la variable DATABASE_URL.
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./bibliotech.db")

# [V07] Secret JWT et mot de passe administrateur écrits en dur dans le code.
SECRET_KEY = "secret123"
ADMIN_DEFAULT_PASSWORD = "admin123"

JWT_ALGORITHM = "HS256"
TOKEN_DURATION_MINUTES = 60 * 24 * 30  # 30 jours

# [V11] Mode debug activé : les erreurs affichent la trace technique.
DEBUG = True

# Règles métier (voir docs/02_regles_metier.md)
MAX_PRETS_ACTIFS = 3  # RM1
DUREE_PRET_JOURS = 14  # RM4
MAX_PROLONGATIONS = 1  # RM4
PENALITE_PAR_JOUR = 0.5  # RM5 (en dinars)
PENALITE_PLAFOND = 10.0  # RM5

OPENLIBRARY_URL = os.environ.get("OPENLIBRARY_URL", "https://openlibrary.org")
