# 2. Architecture et carte du code

Application **BiblioTech** : FastAPI (API REST + pages HTML Jinja2), SQLAlchemy 2, SQLite (par défaut) ou PostgreSQL (`DATABASE_URL`). Détails complets : `docs/01_rapport_conception.md`.

## Arborescence

```
app/
  __main__.py          python -m app -> uvicorn (HOST, PORT ; server_header=False en v2)
  main.py              creer_app() : middleware d'en-têtes de sécurité, gestionnaires d'erreurs, routeurs
  config.py            variables d'environnement : SECRET_KEY, ADMIN_PASSWORD, DATABASE_URL, PBKDF2_ITERATIONS,
                       TOKEN_DURATION_MINUTES, COOKIE_SECURE, DEBUG ; constantes des règles RM1-RM5
  database.py          engine, SessionLocal, configurer(url), init_db()
  models.py            Utilisateur, Categorie, Auteur, Livre (N-N auteurs), Exemplaire, Pret, Reservation,
                       Penalite, JournalAudit ; énumérations Role, StatutPret, etc.
  schemas.py           Pydantic ; politique de mot de passe (V16) ; inscription sans champ role (V15)
  securite.py          PBKDF2 (V06), JWT (V07), dépendances utilisateur_courant / exiger_roles / personnel / admin_seulement
  audit.py             journaliser(db, action, utilisateur_id, cible, details, ip)
  services/regles.py   règles métier PURES : isbn13_valide (RM6), calculer_penalite (RM5),
                       verifier_droit_emprunt (RM1/RM2), verifier_prolongation (RM4), automates (RM8)
  services/catalogue.py   recherche (V01/Q01), CRUD livres/catégories/auteurs/exemplaires, DR4
  services/prets.py       workflow des prêts ; v2 : transaction unique + UPDATE conditionnel (Q02)
  services/reservations.py  RM7 et pénalités
  services/utilisateurs.py  authentifier (anti-force brute V08, audit V13), inscription, RM9 dernier admin
  services/tableau_de_bord.py  indicateurs agrégés
  integrations/openlibrary.py  appel à l'API externe Open Library (V14)
  api/                 auth.py, catalogue.py, prets.py, admin.py (42 opérations /api)
  web/routes.py        pages HTML ; jeton anti-CSRF (V17) ; filtres stricts (DR6)
  templates/*.html, static/style.css
scripts/
  seed.py              données de démo reproductibles (graine 42) : 10 000 livres, comptes de test
  campagne.py          lance TOUTES les couches de test -> reports/<phase>/ + resume.json
  verifications_dast.py  contrôles D01-D12 en boîte noire (style TP 3)
  compter_requetes.py  nombre de requêtes SQL d'une recherche (preuve Q01 : 94 -> 4)
  portabilite.py       P1 docker compose + PostgreSQL, P2 tests sous Linux Python 3.11
  exporter_pdf.py      docs/*.md + README -> docs/pdf/*.pdf (Markdown -> HTML -> Chrome headless ; Mermaid via CDN)
tests/                 voir 03_tests_et_outils.md
reports/avant, reports/apres, reports/portabilite
docs/01..08            livrables (voir README.md) ; docs/pdf/ = versions PDF générées
Dockerfile, docker-compose.yml, .env.exemple, .github/workflows/ci.yml
```

## Comptes de démonstration (créés par `scripts/seed.py`)

| Rôle | E-mail | Mot de passe |
|---|---|---|
| Admin | admin@bibliotech.tn | v1 : `admin123` (en dur, faille V07). v2 : variable `ADMIN_PASSWORD`, sinon valeur aléatoire affichée dans le journal du serveur |
| Bibliothécaire | biblio@bibliotech.tn | `Biblio#2026` |
| Adhérents | adherent@bibliotech.tn, adherent1 à adherent50@bibliotech.tn | `Adherent#2026` |

Répartition des comptes adhérents selon les tests :
- adherent3 à adherent5 : contrôles DAST (D08 **bloque** adherent4 pendant 15 min) ;
- adherent10 à adherent49 : Locust ;
- adherent11 à adherent13 avec les livres « (401) » à « (403) » : E2E (un jeu par navigateur) ;
- adherent20 : Newman.

## Où se trouvent les failles (version v1.0)

Pour voir une faille : `git show v1.0-vulnerable:<fichier>`. Dans le code v1, chaque faille est marquée par un commentaire `# [Vxx]`. En v2, le marqueur devient `[Vxx corrigé]`. Pour les lister : `git grep -n "\[V" v1.0-vulnerable -- app`.

| ID | Faille | Fichier (v1) | Commit de correction |
|---|---|---|---|
| V01 | Injection SQL dans la recherche | services/catalogue.py | 183ab98 |
| V02 | XSS réfléchi (`\|safe`) | templates/catalogue.html | 40dfea0 |
| V04 | IDOR sur un prêt | services/prets.py | 09b0cd9 |
| V05 | DELETE livre sans contrôle de rôle | api/catalogue.py | 09b0cd9 |
| V06 | MD5 sans sel | securite.py | ce2eeac |
| V07 | Secrets en dur, jeton de 30 jours | config.py | ce2eeac |
| V08 | Pas d'anti-force brute | services/utilisateurs.py | ce2eeac |
| V09 | En-têtes absents, `server: uvicorn` | main.py, __main__.py | c7f2c73 |
| V10 | Cookie sans HttpOnly | web/routes.py | c7f2c73 |
| V11 | Mode debug, traces techniques | config.py, main.py | c7f2c73 |
| V12 | Dépendances vulnérables (Jinja2 3.1.2, PyJWT 1.7.1, urllib3 1.26.20) | requirements.txt | 129b465 |
| V13 | Échecs de connexion non journalisés | services/utilisateurs.py | ce2eeac |
| V14 | `verify=False`, pas de timeout, `except: pass` | integrations/openlibrary.py | aaf546b |
| V15 | Affectation de masse du rôle | schemas.py, services/utilisateurs.py | 09b0cd9 |
| V16 | Pas de politique de mot de passe | schemas.py | 09b0cd9 |
| V17 | Pas de jeton anti-CSRF (**trouvé par ZAP**, non prévu) | web/routes.py, templates | 6f7d463 |
| Q01 | Requêtes N+1 (94 requêtes par page), pas d'index | services/catalogue.py | 183ab98 |
| Q02 | Prêt non atomique, condition de course | services/prets.py | 24897f3 |
| Q03 | Panne de l'API externe masquée | integrations/openlibrary.py | aaf546b |
| DR4 | Erreur 500 en supprimant un livre avec historique (**trouvé par Newman**) | services/catalogue.py | 6f7d463 |
| DR5 | Erreur 500 avec un numéro de page énorme (**trouvé par ZAP**) | api/catalogue.py, web/routes.py | 6f7d463 |
| DR6 | Validation incohérente des filtres : faux positifs ZAP « Path Traversal » et « File Inclusion » | web/routes.py | 2 commits « fix(DR6) » (773a52f, c3141de) |

DR1 à DR3 (filtres vides en 422, débordement mobile, cache de session dans les tests) ont été trouvés par les tests E2E et d'intégration, et corrigés **avant** le tag v1. Catalogue complet : `docs/03_catalogue_vulnerabilites.md`.

## Historique Git (forme)

```
main : commits v1 (structure -> modèle -> services -> tests) -> tag v1.0-vulnerable
     -> outils DAST D11/D12 -> rapports AVANT
     -> merge de la branche « securisation » (un commit fix(...) par famille de failles, Docker/CI, docs)
     -> refactor maintenabilité -> README -> fix(DR6) -> script de portabilité -> tag v2.0-securisee
     -> rapports APRÈS, portabilité, docs 05-07 (voir 05_taches_restantes.md)
```
