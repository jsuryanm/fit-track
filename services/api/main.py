"""FastAPI app. On Lambda: `handler = Mangum(app)` behind an API Gateway HTTP API with one catch-all route."""

from fastapi import FastAPI
from mangum import Mangum

from ippt import __version__
from services.api.routers import attempts, clips, health, me

app = FastAPI(title="IPPT Rep Scoring API", version=__version__, root_path="/api")
for module in (me, attempts, clips, health):
    app.include_router(module.router)


handler = Mangum(app, lifespan="off", api_gateway_base_path="/api")
