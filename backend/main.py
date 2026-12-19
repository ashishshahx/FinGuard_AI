"""FastAPI application entry point for FinGuard AI."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.core.config import get_cors_origins
from backend.core.exceptions import register_exception_handlers
from backend.core.logging import logger
from backend.core.state import app_state
from backend.routers import (
    datasets,
    eda,
    explainability,
    graph,
    health,
    prediction,
    transactions,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("Starting FinGuard AI FastAPI backend...")
    bundle = app_state.load_model()
    if bundle is not None:
        logger.info("GAT model preloaded and cached in memory.")
    else:
        logger.warning("GAT model not preloaded at startup.")
    yield
    logger.info("Shutting down FinGuard AI FastAPI backend.")


app = FastAPI(
    title="FinGuard AI API",
    description="An explainable Graph Neural Network platform for identifying suspicious transactions and potential fraud rings.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(health.router)
app.include_router(datasets.router)
app.include_router(eda.router)
app.include_router(transactions.router)
app.include_router(prediction.router)
app.include_router(graph.router)
app.include_router(explainability.router)
