"""Point d'entrée de l'application BiblioTech (FastAPI)."""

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
        debug=config.DEBUG,  # [V11] traces techniques renvoyées au client
        lifespan=cycle_de_vie,
    )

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
