"""FastAPI app. On Lambda: `handler = Mangum(app)` behind an API Gateway HTTP API with one catch-all route."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from mangum import Mangum

from ippt import __version__
from ippt.exceptions import AuthError
from services.api.routers import attempts, clips, health, me

app = FastAPI(title="IPPT Rep Scoring API", version=__version__, root_path="/api")
for module in (me, attempts, clips, health):
    app.include_router(module.router)


@app.exception_handler(AuthError)
def auth_error(_: Request, exc: AuthError) -> JSONResponse:
    return JSONResponse({"detail": str(exc)}, status_code=401)


handler = Mangum(app, lifespan="off", api_gateway_base_path="/api")
