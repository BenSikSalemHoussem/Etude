# 5. État d'avancement et tâches restantes

*Dernière mise à jour : voir la date du dernier commit qui modifie ce fichier (`git log -1 -- contexte_ia/05_taches_restantes.md`).*

## Terminé ✅

- [x] Application complète (cahier des charges §4) : 3 rôles, 9 entités, 2 workflows, tableau de bord, recherche sur 10 000 livres, audit, 9 règles métier.
- [x] Version `v1.0-vulnerable` (16 failles, 3 défauts) et campagne AVANT complète dans `reports/avant/`.
- [x] Corrections V01-V17, Q01-Q03, DR4-DR6 : un commit chacune, tag `v2.0-securisee`.
- [x] Toutes les couches de test : unitaires, intégration, sécurité, fiabilité, E2E 3 navigateurs + axe, Newman, Locust, Bandit, pip-audit, ZAP, Ruff/Radon.
- [x] Dockerfile, docker-compose (PostgreSQL), CI GitHub Actions.
- [x] docs 01, 02, 03, 04, 08, README.

## En cours / à faire ⏳

- [ ] Fin de la campagne APRÈS (relance complète sur le tag final). Ensuite, copier `contexte_ia/../` scratch `zap_passe1` dans `reports/apres/dast/passe1/` et commiter `reports/apres`.
- [ ] Lancer `python -m scripts.portabilite` (P1 docker compose + PostgreSQL, P2 Linux Python 3.11) et commiter `reports/portabilite/`.
- [ ] `docs/05_rapport_securite_avant_apres.md` : remplacer les marqueurs `@@…@@` par les vrais chiffres de `reports/apres/resume.json`.
- [ ] Écrire `docs/06_matrice_tracabilite.md` (exigence ↔ test ↔ outil ↔ résultat avant / après).
- [ ] Écrire `docs/07_rapport_conformite_iso25010.md` (8 caractéristiques, preuves, mesures).
- [ ] Mettre à jour `docs/03` : V10 en v1 avait SameSite=Lax par défaut (Starlette), le seul défaut était l'absence de HttpOnly et de Secure. Ajouter DR6.
- [ ] Commit final. Supprimer les worktrees temporaires (`git worktree prune`).

## Idées facultatives (si le temps le permet)

- Pousser sur GitHub pour que la CI tourne réellement. Elle donnerait la preuve multi-OS (Windows, macOS, Linux). Penser à demander l'accord de l'étudiant avant de publier.
- Exporter les documents en PDF ou Word pour le rendu.
- Préparer les diapositives de soutenance. Démonstration conseillée : (1) attaque UNION sur v1 → fuite des empreintes ; (2) la même requête sur v2 ; (3) lancer `pytest tests/security` sur les deux versions ; (4) ouvrir les rapports ZAP avant / après.
- SonarQube (optionnel dans le TP 4) : `docker run -d -p 9000:9000 sonarqube:community`.
