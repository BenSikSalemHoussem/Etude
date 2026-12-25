# Dossier de passation : à lire en premier

Ce dossier `contexte_ia/` permet à **une autre conversation Claude** (ou à une autre personne, sur un autre Mac) de reprendre le projet sans rien perdre : continuer, modifier, corriger ou expliquer.

## Comment l'utiliser

**Avec Claude Code (terminal).**
1. Ouvrir un terminal dans le dossier du projet : `cd "projet Qualité logicielle et automatisation des tests"`.
2. Lancer `claude`. Le fichier `CLAUDE.md` à la racine est chargé automatiquement et renvoie ici.
3. Demander par exemple : *« Lis contexte_ia/ puis explique-moi la faille V01 »* ou *« Continue les tâches restantes de contexte_ia/05_taches_restantes.md »*.

**Avec claude.ai (navigateur) ou une autre IA.**
Joindre les fichiers de ce dossier (au minimum 00, 01, 02 et 05) au premier message, puis poser la question.

## Contenu du dossier

| Fichier | À quoi il sert |
|---|---|
| `00_LIRE_EN_PREMIER.md` | Ce fichier : mode d'emploi |
| `01_contexte_et_consignes.md` | Le sujet (cahier des charges), le cours, les choix faits avec l'étudiant, les règles à respecter |
| `02_architecture_et_code.md` | Carte du code : quel fichier fait quoi, où se trouve chaque faille |
| `03_tests_et_outils.md` | Comment lancer chaque couche de test, où sont les rapports, pièges connus |
| `04_journal_des_decisions.md` | Historique : ce qui a été fait, dans quel ordre, pourquoi, et les problèmes rencontrés |
| `05_taches_restantes.md` | État d'avancement et liste de ce qui reste à faire |
| `06_reprendre_sur_un_autre_mac.md` | Installation complète sur une nouvelle machine |
| `07_questions_soutenance.md` | Questions probables à la soutenance et éléments de réponse |

## Règles pour l'IA qui reprend

- **Répondre en français.** L'étudiant écrit en français, et tous les livrables sont en français.
- **Règle d'or du cahier des charges.** Ne jamais affirmer un résultat de test sans exécution réelle. Si un outil ne peut pas tourner, l'écrire comme « NON EXÉCUTÉ » avec la raison et la procédure. Ne jamais inventer de chiffres.
- **Ne pas modifier la version `v1.0-vulnerable`.** Elle est volontairement vulnérable et sert de référence « avant ». Ne jamais l'exposer sur un réseau (uniquement 127.0.0.1).
- **Un commit par correction**, avec un message qui cite l'identifiant (V01, Q02, DR4…) et le test de confirmation. Terminer chaque message de commit par la ligne `Co-Authored-By` indiquée par l'outil.
- Les chiffres des documents `docs/05` à `docs/07` doivent venir de `reports/avant/resume.json` et `reports/apres/resume.json`.
