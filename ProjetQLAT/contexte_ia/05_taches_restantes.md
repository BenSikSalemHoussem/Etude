# 5. État d'avancement et tâches restantes

*État au 25/11/2026. Mettre ce fichier à jour à chaque tâche terminée.*

## Terminé ✅

- [x] Application complète (cahier des charges §4) : 3 rôles, 9 entités, 2 workflows, tableau de bord, recherche sur 10 000 livres, audit, 9 règles métier.
- [x] `v1.0-vulnerable` (16 failles, 3 défauts) et campagne AVANT complète : `reports/avant/`.
- [x] Corrections V01-V17, Q01-Q03, DR4-DR6 (un commit chacune). Tag `v2.0-securisee`. Campagne APRÈS complète : `reports/apres/`.
- [x] Résultats APRÈS : Bandit 0, pip-audit 0, ZAP 0 High/Medium/Low (6 Info), DAST 12/12, tests 140 + sécurité 23 + fiabilité 12 + E2E 22 (+8 ignorés), Newman 38/38, Locust p95 max 61 ms.
- [x] Portabilité : P1 docker compose + PostgreSQL 17 (DAST 12/12, Newman 38/38), P2 Linux Python 3.11 (175 tests). Voir `reports/portabilite/`.
- [x] Tous les documents `docs/01` à `docs/08`, README, CLAUDE.md, `contexte_ia/`.
- [x] **Versions PDF** (25/11/2026) : `docs/pdf/` (8 documents + README + `BiblioTech_dossier_complet.pdf` avec page de garde et sommaire), générées par `python -m scripts.exporter_pdf`. À relancer après toute modification d'un document. Le HTML brut des documents est volontairement affiché comme du texte (les charges utiles XSS citées dans les docs 03 et 05 bloquaient Chrome).
- [x] Poussé sur GitHub : https://github.com/BenSikSalemHoussem/ProjetQLAT (dépôt privé, branche `main` et 2 tags). Le commit initial du dépôt (README de 2 lignes) a été fusionné, sans force push.

## À faire / à vérifier ⏳

- [ ] **Vérifier la CI GitHub Actions** (onglet *Actions* du dépôt). Si elle réussit, ajouter le résultat (preuve P3) dans `docs/07_rapport_conformite_iso25010.md` §6.8 et `docs/06`. Si un job échoue (par exemple Windows), corriger et documenter. Ne rien affirmer avant d'avoir vu le résultat.
- [ ] Facultatif : diapositives de soutenance. Démonstration conseillée : (1) attaque UNION sur v1 → fuite des empreintes ; (2) la même requête sur v2 ; (3) `pytest tests/security` sur les deux versions ; (4) rapports ZAP avant / après ; (5) Locust.
- [ ] Facultatif : SonarQube (option du TP 4) : `docker run -d -p 9000:9000 sonarqube:community`.
- [ ] Indiquer les noms des membres du groupe (2 ou 3 étudiants) dans le README et les documents.
