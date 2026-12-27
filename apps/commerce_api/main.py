
from fastapi import FastAPI

from apps.commerce_api.api.routes.health import (
    router as health_router
)

from apps.commerce_api.api.routes.evaluation import (
    router as evaluation_router
)

from apps.commerce_api.api.routes.auth import (
    router as auth_router
)

from apps.commerce_api.api.routes.restaurants import (
    router as restaurants_router
)


app = FastAPI(
    title="Twiggy Commerce API",
    description="Food ordering backend for Twiggy Genie",
    version="1.0.0"
)


app.include_router(
    health_router,
    prefix="/api"
)

app.include_router(
    evaluation_router,
    prefix="/api"
)

app.include_router(
    auth_router,
    prefix="/api"
)

app.include_router(
    restaurants_router,
    prefix="/api"
)


@app.get("/")
def root():

    return {
        "message": "Welcome to Twiggy Commerce API",
        "status": "running",
        "version": "1.0.0"
    }
