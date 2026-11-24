# 1. Contexte et consignes

## Le module et le sujet

- **Module :** Qualité logicielle et automatisation des tests (cycle ingénieur, 5e année). Enseignant : Dr BELDI Makrem.
- **Sujet :** « Développement d'une application logicielle conforme à la norme ISO/IEC 25010 ». Groupe de 2 à 3 étudiants, durée indicative de 4 à 6 semaines.
- **Documents d'origine** (dossier parent `../`, hors projet) :
  - `Cahier des Charges Projet ISO25010.pdf` : le sujet officiel.
  - `Chapitre I Qualite Logicielle ISO25010.pdf`, `Chapitre 2 Fondamentaux des Tests.pdf` et les fiches de révision : le cours.
  - `ing5sglsiatestdescuritduneapplicationenmarch/TP3 Securite DAST.pdf` : TP 3, ZAP et Burp. Méthode : tests manuels D01-D07, scan, fiche d'analyse des alertes (V/F), correction, nouveau scan.
  - `ing5sglsiafwdtpn4testsdescuritsastsca/TP4 Securite SAST & SCA.docx` : TP 4, Bandit et pip-audit, rapport « avant / après ».
  - `TD 1` (pytest, couverture), `TD2` (boîte noire : partitions, valeurs limites).

## Ce qu'impose le cahier des charges (résumé)

**§4 Exigences fonctionnelles minimales :**
- au moins 3 rôles ;
- au moins 4 entités liées (1-N, N-N) avec CRUD ;
- au moins un workflow à statuts ;
- un tableau de bord avec filtres ;
- une recherche sur une entité à fort volume ;
- un journal d'audit ;
- au moins 5 règles métier testables.

**§6 Qualité.** Les 8 caractéristiques ISO 25010 : aptitude fonctionnelle, performance (ex. < 500 ms à 20 utilisateurs), compatibilité (≥ 2 navigateurs ou API externe), facilité d'utilisation, fiabilité, sécurité (OWASP Top 10, SAST/SCA/DAST), maintenabilité, portabilité (Docker). Pour chacune : une exigence et au moins un test ou outil.

**§7 Couches de test.** Unitaires, intégration, API, E2E, performance, fiabilité, SAST, SCA, DAST, qualité du code, compatibilité, portabilité.

**§8 Livrables :**
- dépôt Git avec historique ;
- rapport de conception ;
- matrice de traçabilité ;
- jeux de tests exécutables et rapports ;
- rapport de conformité ISO 25010 avec preuves ;
- guide d'installation ;
- soutenance avec démonstration en direct de l'application et d'au moins 2 couches de test.

**Règle d'or :** aucun résultat sans preuve d'exécution réelle.

## Choix validés par l'étudiant

| Question | Réponse de l'étudiant |
|---|---|
| Dépôt existant ou nouvelle application ? | **Créer l'application** (et donner un plan avant de commencer) |
| Domaine | **Bibliothèque / médiathèque** |
| Stack | **FastAPI + Jinja2 + SQLite / PostgreSQL** (Python, comme les TP) |
| Conception préalable avec le plugin EGM ? | Non, commencer directement |
| Organisation | Tout le travail dans le dossier « projet Qualité logicielle et automatisation des tests », organisé en sous-dossiers |
| Approche sécurité | L'application doit **contenir des failles pour appliquer les tests et faire un rapport avant / après comme dans les TP**. L'étudiant a ajouté : « si tu as une meilleure idée, vas-y » |

**« Meilleure idée » retenue.** La démarche avant / après est étendue à **toutes** les caractéristiques, pas seulement à la sécurité :
- deux versions taguées dans Git : `v1.0-vulnerable` et `v2.0-securisee` ;
- 16 failles volontaires (V01-V16) et 3 défauts de qualité (Q01 performance, Q02-Q03 fiabilité) ;
- un commit par correction avec son test de confirmation ;
- la même campagne automatisée sur les deux versions ;
- les défauts **non prévus** trouvés par les outils (V17 CSRF et DR5 par ZAP, DR4 par Newman) sont documentés : c'est une vraie preuve de l'utilité des tests.

## Préférences de l'étudiant

- Langue : **français**.
- Machine : macOS (Intel), Python 3.13, Node 24, Java 17, Docker Desktop.
- L'étudiant a demandé ce dossier `contexte_ia/` pour pouvoir continuer dans une autre conversation ou sur un autre Mac.
