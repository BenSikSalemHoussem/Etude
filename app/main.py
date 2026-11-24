"""Point d'entrée de l'application BiblioTech (FastAPI)."""

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app import config, database
from app.api import admin, auth, catalogue, prets
from app.services.erreurs import Interdit, NonTrouve, ServiceExterneIndisponible
from app.services.regles import RegleMetierError
from app.services.utilisateurs import creer_admin_initial
from app.web import routes as web

journal = logging.getLogger("bibliotech")

# [V09 corrigé] En-têtes de sécurité ajoutés à toutes les réponses.
CSP_APPLICATION = (
    "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "form-action 'self'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
)
# La documentation Swagger (/docs) charge son code depuis cdn.jsdelivr.net avec un script en ligne.
CSP_DOCUMENTATION = (
    "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' https://cdn.jsdelivr.net; img-src 'self' data: https://fastapi.tiangolo.com; "
    "frame-ancestors 'none'; base-uri 'self'; object-src 'none'"
)
ENTETES_SECURITE = {
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
}


@asynccontextmanager
async def cycle_de_vie(_: FastAPI):
    database.init_db()
    with database.SessionLocal() as db:
        creer_admin_initial(db)
    yield


def creer_app() -> FastAPI:
    app = FastAPI(
        title="BiblioTech",
        description="Gestion de bibliothèque : projet qualité logicielle ISO/IEC 25010",
        version="1.0.0",
        debug=config.DEBUG,  # [V11 corrigé] False par défaut
        lifespan=cycle_de_vie,
    )

    @app.middleware("http")
    async def entetes_de_securite(request: Request, call_next):
        reponse = await call_next(request)
        documentation = request.url.path in ("/docs", "/redoc")
        reponse.headers["Content-Security-Policy"] = CSP_DOCUMENTATION if documentation else CSP_APPLICATION
        if not documentation:  # la page Swagger charge des ressources d'un CDN
            reponse.headers["Cross-Origin-Embedder-Policy"] = "require-corp"
        for nom, valeur in ENTETES_SECURITE.items():
            reponse.headers[nom] = valeur
        if not request.url.path.startswith("/static/"):
            reponse.headers["Cache-Control"] = "no-store"
        return reponse

    @app.exception_handler(Exception)
    async def erreur_interne(request: Request, exc: Exception):
        # [V11 corrigé] Détail journalisé côté serveur, message générique côté client.
        journal.exception("Erreur interne sur %s %s", request.method, request.url.path)
        return JSONResponse({"detail": "Erreur interne du serveur."}, status_code=500)

    @app.exception_handler(RegleMetierError)
    async def regle_metier(_: Request, exc: RegleMetierError):
        return JSONResponse({"detail": exc.message, "regle": exc.code}, status_code=409)

    @app.exception_handler(NonTrouve)
    async def non_trouve(_: Request, exc: NonTrouve):
        return JSONResponse({"detail": str(exc)}, status_code=404)

    @app.exception_handler(Interdit)
    async def interdit(_: Request, exc: Interdit):
        return JSONResponse({"detail": str(exc)}, status_code=403)

    @app.exception_handler(ServiceExterneIndisponible)
    async def externe(_: Request, exc: ServiceExterneIndisponible):
        return JSONResponse({"detail": str(exc)}, status_code=503)

    @app.get("/sante", tags=["Supervision"])
    def sante():
        return {"statut": "ok"}

    app.include_router(auth.router)
    app.include_router(catalogue.router)
    app.include_router(prets.router)
    app.include_router(admin.router)
    app.include_router(web.router)
    app.mount(
        "/static",
        StaticFiles(directory=str(Path(__file__).resolve().parent / "static")),
        name="static",
    )
    return app


app = creer_app()
