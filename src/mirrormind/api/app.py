"""Compose HTTP routes. Business work belongs in feature modules."""

from fastapi import FastAPI

from mirrormind import __version__

from .auth import OIDCAuthenticator, OIDCSettings
from .routes import decisions, scenarios, system


def create_app(
    oidc_settings: OIDCSettings | None = None,
) -> FastAPI:
    """Build API with explicit OIDC configuration or fail-closed env settings."""
    settings = oidc_settings or OIDCSettings.from_environment()

    application = FastAPI(
        title="MirrorMind",
        version=__version__,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )
    application.state.oidc_authenticator = (
        OIDCAuthenticator(settings) if settings is not None else None
    )
    application.include_router(system.router)
    application.include_router(scenarios.router)
    application.include_router(decisions.router)
    return application


app = create_app()
