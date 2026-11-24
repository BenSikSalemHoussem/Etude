# 6. Reprendre le projet sur une autre machine

## Copier le projet

Copier tout le dossier, **y compris le dossier caché `.git`** : il contient l'historique et les tags v1 et v2, indispensables. Le dossier `.venv` ne se copie pas : il faut le recréer.

```bash
# Sur l'ancienne machine : archive sans l'environnement virtuel
cd "/chemin/vers/test folder"
zip -r projet.zip "projet Qualité logicielle et automatisation des tests" -x "*/.venv/*" "*/__pycache__/*"
```

## Installer (macOS ou Linux)

```bash
cd "projet Qualité logicielle et automatisation des tests"
git log --oneline | head -5 && git tag      # vérifier : v1.0-vulnerable et v2.0-securisee
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
python -m playwright install chromium firefox webkit
python -m pytest tests --ignore=tests/e2e -q   # doit afficher « 173 passed » environ
```

Windows : `python -m venv .venv` puis `.venv\Scripts\activate`. Les autres commandes sont identiques.

Outils externes facultatifs :
- **Node.js** pour Newman (`npx`) ;
- **Docker Desktop** pour ZAP, docker compose et le test de portabilité ;
- **Claude Code** : `npm install -g @anthropic-ai/claude-code`, puis `claude` dans le dossier.

## Lancer l'application

```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_urlsafe(48))")
export ADMIN_PASSWORD='Admin#2026x'
python -m scripts.seed --reset && python -m app     # http://127.0.0.1:8000
```

Ou avec Docker : `cp .env.exemple .env` (puis l'éditer) et `docker compose up --build -d --wait`.

## Revenir à la version vulnérable (démonstration)

```bash
git switch --detach v1.0-vulnerable
python3 -m venv .venv-v1 && .venv-v1/bin/pip install -r requirements.txt
DATABASE_URL=sqlite:///./v1.db .venv-v1/bin/python -m scripts.seed && DATABASE_URL=sqlite:///./v1.db .venv-v1/bin/python -m app
# Attaque : http://127.0.0.1:8000/api/livres?q=zzz')%20UNION%20SELECT%20id,email,mot_de_passe_hash,0%20FROM%20utilisateurs%20--
git switch main
```
