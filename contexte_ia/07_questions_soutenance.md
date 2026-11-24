# 7. Questions probables à la soutenance (et pistes de réponse)

**Pourquoi des failles volontaires ?**
Pour prouver que chaque outil détecte réellement quelque chose : une mesure avant / après, comme dans les TP 3 et 4. Un scan qui ne trouve rien sur une application déjà saine ne prouve pas que l'outil fonctionne. Les outils ont aussi trouvé des défauts que nous n'avions **pas** planifiés (V17 CSRF et DR5 par ZAP, DR4 par Newman) : c'est la meilleure preuve de leur utilité.

**Différence entre SAST, SCA et DAST ?**
- **SAST** (Bandit) : il lit le code sans l'exécuter et donne la ligne fautive. Il ne voit ni la configuration ni la logique d'accès.
- **SCA** (pip-audit) : il cherche des CVE connues dans les dépendances.
- **DAST** (ZAP, D01-D12) : il attaque l'application en marche, en boîte noire. Il confirme l'exploitabilité, mais n'indique pas la ligne à corriger.

Voir le tableau du document 05, § 5.7.

**Pourquoi `' OR '1'='1` ne marche pas tel quel ici ?**
La requête de la v1 entoure la saisie de `lower('%…%')`. L'attaquant doit fermer la parenthèse : `x') OR 1=1 --`. Cela montre qu'une injection s'adapte au contexte SQL.

**Comment savez-vous qu'une alerte est un faux positif ?**
Exemple de « Path Traversal » sur `categorie_id` : aucun fichier n'est lu à partir d'un paramètre. ZAP compare la similarité des réponses, et un filtre invalide était ignoré. Nous avons vérifié dans le code, puis durci la validation (DR6) et relancé le scan. Second exemple : « XSS DOM » alors que l'application ne contient aucun JavaScript.

**Pourquoi PBKDF2 et pas MD5 ?**
MD5 est conçu pour être rapide, donc il se casse vite. Sans sel, deux mots de passe identiques ont la même empreinte, et des tables précalculées existent. PBKDF2 avec 600 000 itérations et un sel aléatoire rend chaque essai coûteux. La contrepartie : la connexion est plus lente. Elle est mesurée par Locust et acceptée.

**Comment avez-vous testé la concurrence (Q02) ?**
F03 crée deux demandes sur le même exemplaire. La session B lit l'exemplaire (`DISPONIBLE`), puis la session A le prête. En v1, B valide quand même : deux prêts actifs. En v2, l'instruction `UPDATE … WHERE statut='DISPONIBLE'` ne modifie aucune ligne, donc B est refusé. Le test est déterministe parce que l'entrelacement est forcé.

**Pourquoi refaire tout le scan après correction ?**
Pour le test de confirmation (la faille a disparu) et pour le test de régression (rien d'autre n'est cassé, aucune nouvelle alerte). C'est la question 4 du TP 3.

**Où placer chaque test dans une CI ?**
- Unitaires et SAST/SCA à chaque commit : rapides, sans serveur.
- Intégration et sécurité ensuite.
- E2E, DAST et charge en fin de chaîne : il faut une application déployée.

Voir `.github/workflows/ci.yml`.

**La performance s'est améliorée de combien ?**
Recherche : 94 requêtes SQL par page → 4. Le p95 passe d'environ 240 ms à environ 40 ms (20 utilisateurs). Les chiffres exacts sont dans `reports/*/resume.json` et le document 07.

**Comment prouvez-vous la portabilité ?**
- `docker compose up` sur une base PostgreSQL neuve.
- Suite de tests rejouée dans un conteneur Linux avec Python 3.11 (développement sous macOS avec Python 3.13).
- CI configurée pour 3 OS × 3 versions de Python.
