# 3. Tests, outils et rapports

## Couches de test

| Dossier | Contenu | Outil | Nombre (v2) |
|---|---|---|---|
| `tests/unit` | Règles pures : ISBN, pénalités (valeurs limites), quotas, automates (5 transitions valides + 20 invalides) | pytest | environ 75 |
| `tests/integration` | API ↔ base : CRUD, workflow des prêts RM1-RM9, rôles, audit, tableau de bord, pages web | pytest + TestClient | environ 60 |
| `tests/security` | Un test par faille (S01-S15), qui affirme le **comportement sûr** : il échoue en v1 et réussit en v2 | pytest | 23 |
| `tests/reliability` | F01-F02 panne au milieu d'une transaction, F03 concurrence (lecture périmée), F04 API externe en panne, F05 redémarrage, F06 idempotence, F07 entrées malformées, F08 rollback, F09 page démesurée | pytest | 12 |
| `tests/e2e` | Parcours Playwright sur chromium, firefox et webkit, accessibilité axe-core (E07, Chromium seulement), mobile 390 px | Playwright | 30 (22 réussis + 8 ignorés volontairement) |
| `tests/api` | Collection Postman `bibliotech.postman_collection.json` (A01-A23) | Newman via npx | 23 requêtes |
| `tests/perf/locustfile.py` | 20 utilisateurs (adhérents et bibliothécaires), 60 s | Locust | – |

`tests/conftest.py` :
- crée une base SQLite temporaire par test ;
- fixtures `client`, `client_sans_exceptions`, `db`, `comptes`, `h` (en-têtes par rôle : `h["admin"]`, `h["biblio"]`, `h["adherent"]`, `h["adherent2"]`) et `catalogue` (3 livres, 4 exemplaires) ;
- fixe `PBKDF2_ITERATIONS=1000` pour accélérer les tests.

**Interface web en v2.** Chaque formulaire POST exige le jeton CSRF. Dans les tests, utiliser le helper `soumettre(client, url, data)` de `tests/integration/test_interface_web.py` (il fait d'abord un GET de `/connexion` pour obtenir le cookie `csrf_token`).

## Lancer

```bash
source .venv/bin/activate
python -m pytest tests/unit tests/integration --cov=app       # fonctionnel + couverture
python -m pytest tests/security tests/reliability -v
python -m pytest tests/e2e                                     # démarre son propre serveur
python -m scripts.campagne --phase derniers                    # TOUT -> reports/derniers/ (non versionné)
python -m scripts.campagne --phase apres --etapes sast,sca     # quelques étapes seulement
python -m scripts.portabilite                                  # Docker requis
```

Étapes de `campagne.py`, dans l'ordre : `tests, securite, fiabilite, sast, sca, qualite, zap, dast, api, e2e, perf`. Les 4 dernières démarrent un serveur sur le port 8000 avec 10 000 livres. ZAP utilise un second serveur (port 8010, 40 livres) et le conteneur `ghcr.io/zaproxy/zaproxy:stable` via `host.docker.internal`. Le résumé chiffré est écrit dans `reports/<phase>/resume.json`.

## Rapports versionnés

- `reports/avant/` : campagne sur `v1.0-vulnerable` (commit c6b81a9). Les étapes `dast` et `perf` ont été relancées après la correction des outils (commit e580c2a, voir journal).
- `reports/apres/` : campagne sur `v2.0-securisee`. `reports/apres/dast/passe1_faux_positifs/` et `passe2_faux_positif/` contiennent les scans ZAP intermédiaires de la v2 (faux positifs analysés, DR6).
- `reports/portabilite/` : sortie de `scripts/portabilite.py`.
- `reports/*/perf/requetes_sql.txt` : preuve Q01 (94 requêtes SQL → 4).

## Pièges connus

1. **Docker CLI hors du PATH sur ce Mac.** Utiliser `/Applications/Docker.app/Contents/Resources/bin/docker` ou `export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"`. Docker Desktop doit être lancé (`open -a Docker`).
2. **Locust et la v1.** Locust exige urllib3 ≥ 2, alors que la v1 fige urllib3 1.26.20 (faille V12). Pour une campagne sur la v1, passer `LOCUST=/chemin/vers/un/autre/venv/bin/locust`.
3. **Compte bloqué.** D08 bloque adherent4 pendant 15 min (comportement voulu en v2). Ne pas réutiliser ce compte juste après.
4. **Ruff dans la campagne.** L'étape `qualite` analyse `app` et `scripts`. Ne pas éditer de script pendant une campagne : le fichier à moitié écrit serait compté.
5. **Couverture HTML.** coverage.py crée un `.gitignore` dans le dossier HTML. `campagne.py` le supprime pour que le rapport soit versionné.
6. **SQLAlchemy.** L'identity map est faible : pour simuler une « lecture périmée » (F03), garder une référence aux objets lus. Pour relire la base dans un test, appeler `db.expire_all()`.
7. **Ports utilisés.** 8000 (campagne), 8010 (ZAP), 8100 (portabilité), 8765 (essais manuels).
