"""SentinelGuard – FastAPI application entry point."""
from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.routes import (
    alerts_router, analytics_router, auth_router, demo_router,
    health_router, inv_router, model_router, monitoring_router,
    reports_router, txn_router,
)
from backend.app.core.config import get_settings
from backend.app.monitoring.prometheus_metrics import API_REQUESTS

log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    settings = get_settings()
    log.info("SentinelGuard v%s starting (env=%s)", "1.0.0", settings.APP_ENV)

    # Init DB tables + seed
    try:
        from backend.app.db.init_db import init_db
        init_db()
        log.info("Database initialised.")
    except Exception as exc:
        log.error("DB init failed: %s", exc)

    # Warm model cache
    try:
        from backend.app.ml.model_loader import warm_cache
        ok = warm_cache()
        if ok:
            from backend.app.ml.model_loader import get_active_model
            from backend.app.monitoring.prometheus_metrics import ACTIVE_MODEL
            m = get_active_model()
            ACTIVE_MODEL.info({"model_id": m["metadata"]["model_id"]})
    except Exception as exc:
        log.warning("Model warm-up failed (run train_model.py first): %s", exc)

    yield  # app runs

    # Shutdown
    log.info("SentinelGuard shutting down.")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="SentinelGuard API",
        description="Real-Time Banking Fraud Intelligence & Explainable Risk Scoring",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Prometheus request counter middleware ──────────────────────────────────
    @app.middleware("http")
    async def prometheus_middleware(request: Request, call_next):
        start = time.perf_counter()
        response: Response = await call_next(request)
        duration = time.perf_counter() - start
        path = request.url.path
        # Bucket path to avoid high cardinality
        for prefix in ["/transactions", "/alerts", "/analytics", "/reports", "/monitoring", "/investigations", "/auth", "/model", "/demo"]:
            if path.startswith(prefix):
                path = prefix
                break
        API_REQUESTS.labels(
            method=request.method, endpoint=path, status_code=str(response.status_code)
        ).inc()
        return response

    # ── Security headers ──────────────────────────────────────────────────────
    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        return response

    # ── Routers ───────────────────────────────────────────────────────────────
    app.include_router(health_router)
    app.include_router(auth_router)
    app.include_router(model_router)
    app.include_router(txn_router)
    app.include_router(alerts_router)
    app.include_router(analytics_router)
    app.include_router(reports_router)
    app.include_router(monitoring_router)
    app.include_router(inv_router)
    if settings.is_development:
        app.include_router(demo_router)

    # ── Global exception handlers ─────────────────────────────────────────────
    from fastapi import HTTPException
    from fastapi.responses import JSONResponse

    @app.exception_handler(404)
    async def not_found(request, exc):
        return JSONResponse(status_code=404, content={"detail": "Resource not found"})

    @app.exception_handler(500)
    async def server_error(request, exc):
        log.exception("Unhandled error: %s", exc)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn
    s = get_settings()
    uvicorn.run("backend.main:app", host=s.APP_HOST, port=s.APP_PORT, reload=s.is_development)
