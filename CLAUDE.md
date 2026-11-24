# Instructions pour Claude : projet BiblioTech (qualité logicielle ISO/IEC 25010)

- Répondre en **français**.
- Avant toute action, lire le dossier **`contexte_ia/`** : `00_LIRE_EN_PREMIER.md`, puis `01` à `07`. On y trouve le sujet, les choix de l'étudiant, la carte du code, les tests, l'historique et les tâches restantes.
- **Règle d'or** : aucun résultat de test sans exécution réelle. Les chiffres viennent de `reports/*/resume.json`.
- Ne pas modifier le tag `v1.0-vulnerable` (version volontairement vulnérable, à n'exécuter que sur 127.0.0.1).
- Environnement : `source .venv/bin/activate`. Docker : `export PATH="/Applications/Docker.app/Contents/Resources/bin:$PATH"`.
- Tests rapides : `python -m pytest tests --ignore=tests/e2e -q`. Campagne complète : `python -m scripts.campagne --phase derniers`.
- Après chaque tâche terminée, mettre à jour `contexte_ia/05_taches_restantes.md`.
