# 4. Journal des décisions et du déroulement

Ordre chronologique (24 novembre 2026).

1. **Lecture des sources.** Cahier des charges (PDF), TP 3 (DAST : ZAP et Burp, tests D01-D07, fiche V/F) et TP 4 (Bandit, pip-audit, rapport avant / après). Le cours utilise Python, d'où la stack FastAPI.
2. **Plan proposé, puis choix de l'étudiant** (voir 01). L'étudiant a demandé une application avec des failles et un rapport avant / après comme dans les TP.
3. **Construction de la v1.** Modèle (9 entités), règles pures, services, API, pages web, seed de 10 000 livres. Les failles ont été planifiées et marquées `# [Vxx]`.
   - V01 a été ajusté pour que l'attaque UNION soit réellement exploitable : une seule insertion dans `lower(titre || ' ' || isbn) LIKE lower('%…%')` et un saut de ligne avant `ORDER BY`. Charge utile qui fonctionne : `zzz') UNION SELECT id, email, mot_de_passe_hash, 0 FROM utilisateurs --`. Elle affiche le hash MD5 de « admin123 », ce qui crée une chaîne d'attaque V01 → V06 → V07.
4. **Tests écrits avant les corrections.** Les tests de sécurité et de fiabilité affirment le comportement sûr. Sur la v1 : 23 échecs, qui prouvent les failles.
5. **Défauts réels trouvés pendant le développement.** Les tests E2E ont trouvé un filtre vide qui renvoyait une erreur 422 et un débordement sur mobile (DR1, DR2). Les tests d'intégration ont montré un cache de session non relu (DR3). Tout a été corrigé avant le tag v1.
6. **Tag `v1.0-vulnerable`, puis campagne AVANT.**
   - La première exécution a révélé deux problèmes d'outillage, corrigés et commités sur main (e580c2a) : (a) le script DAST réutilisait une connexion fermée après une erreur 500 ; (b) Locust était incompatible avec urllib3 1.26.
   - Les étapes `dast` et `perf` ont ensuite été relancées.
   - ZAP a trouvé, **sans que ce soit prévu** : l'absence de jeton anti-CSRF (devenu V17) et un dépassement d'entier sur `page` (DR5).
   - Newman (A19) a trouvé une erreur 500 en supprimant un livre qui a un historique de prêts (DR4).
7. **Corrections dans un worktree séparé** (branche `securisation`), pour ne pas modifier le code pendant la campagne. Un commit par famille de failles. La v2 utilise un venv séparé (dépendances mises à jour). Ajouts : Dockerfile, docker-compose (PostgreSQL 17), CI GitHub Actions (3 OS × 3 versions de Python).
8. **Fusion dans main, puis refactoring** pour la maintenabilité : complexité ≤ 10 et 0 alerte Ruff (`creer_app` et `authentifier` découpées, StrEnum).
9. **Campagne APRÈS, passe 1.**
   - ZAP signalait encore 2 alertes High (Path Traversal et File Inclusion sur `categorie_id`). Analyse : **faux positifs**. Un filtre invalide était ignoré en silence, et ZAP compare des similarités de réponses. Correction de durcissement DR6 : filtre non numérique refusé (400). Les rapports de la passe 1 sont conservés dans `reports/apres/dast/passe1/`.
   - Locust a eu 2 échecs : il utilisait adherent4, bloqué par D08. Locust utilise désormais adherent10 à adherent49.
   - Le tag `v2.0-securisee` a été déplacé sur le commit final, puis la campagne APRÈS a été relancée en entier.
10. **Passe 2.** Il restait « File Inclusion » (faux positif) : une valeur longue donnait 422 et une courte 400. La validation a été unifiée et la campagne relancée : **ZAP 0 High/Medium/Low**.
11. **Portabilité** (`scripts/portabilite.py`) : P1 et P2 réussis.
12. **Dossier `contexte_ia/`** créé à la demande de l'étudiant. **Push** vers https://github.com/BenSikSalemHoussem/ProjetQLAT, à la demande de l'étudiant : fusion de l'historique initial du dépôt, sans force push, et tags poussés.
13. **Performance.** La v1 respectait déjà l'exigence (p95 max ≈ 240 ms < 500 ms). La v2 l'améliore nettement (p95 ≈ 40 ms) grâce à la correction Q01. La connexion est plus lente en v2 (PBKDF2, 600 000 itérations). C'est un compromis de sécurité volontaire, et la connexion est exclue de l'exigence de consultation.

## Décisions de conception notables

- Réponse **404** (et non 403) pour l'IDOR (V04), afin de ne pas révéler l'existence d'un prêt.
- Même message d'erreur pour un e-mail inconnu et un mauvais mot de passe : pas d'énumération des comptes.
- CSP assouplie seulement sur `/docs` (Swagger a besoin d'un CDN et d'un script en ligne). Risque résiduel accepté.
- Jeton CSRF « double soumission » : cookie HttpOnly SameSite=Strict + champ caché, vérifié par une dépendance de routeur sur tous les POST web. L'API JSON s'appuie sur l'en-tête Bearer et la politique SameSite.
- `marquer_retards` est un endpoint déclenché par le personnel (pas d'ordonnanceur), pour rester simple.
