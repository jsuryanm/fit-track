"""FastAPI app. Run with `uvicorn services.api.main:app`; the web dev server proxies /api to it."""

from fastapi import FastAPI

from ippt import __version__
from services.api.routers import attempts, clips, health, me

# `servers` (not the deprecated root_path) tells the docs page the API sits under /api.
app = FastAPI(title="IPPT Rep Scoring API", version=__version__, servers=[{"url": "/api"}])
for module in (me, attempts, clips, health):
    app.include_router(module.router)
