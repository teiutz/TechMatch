"""TechMatch FastAPI application."""

import os
from contextlib import asynccontextmanager

from backend.app.database import engine
from backend.app.init_db import init_db
from backend.app.recommenders.content_based import (
    load_feature_matrices,
)
from backend.app.routers import (
    interactions,
    preferences,
    products,
    recommendations,
    sessions,
)
from backend.app.services.catalog import (
    initialize_catalog,
    load_products,
)
from backend.app.services.recommendations import (
    validate_recommendation_data,
)
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError


@asynccontextmanager
async def lifespan(app: FastAPI):

    try:
        # Initialize database
        init_db()
        initialize_catalog()

        # Load recommendation data
        app.state.products = load_products()

        app.state.feature_matrices = load_feature_matrices()

        validate_recommendation_data(
            products=app.state.products,
            feature_matrices=app.state.feature_matrices,
        )

        yield

    finally:
        engine.dispose()


app = FastAPI(
    title="TechMatch API",
    description="Hybrid recommendation system for laptops and desktops.",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS Configuration
cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:4200,http://127.0.0.1:4200",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type", "X-Session-ID"],
)

app.include_router(sessions.router)
app.include_router(products.router)
app.include_router(preferences.router)
app.include_router(interactions.router)
app.include_router(recommendations.router)


@app.get("/")
def root():
    return {
        "application": "TechMatch",
        "status": "running",
    }


@app.get("/health")
def health_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable.",
        )

    return {
        "status": "healthy",
        "database": "connected",
    }
