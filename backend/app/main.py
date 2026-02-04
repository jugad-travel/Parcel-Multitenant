"""
Parcel - API Backend Multi-Tenant
SaaS e-commerce API-first pour recommandations de produits basées sur LLM et embeddings
"""
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn

from app.core.config import settings
from app.core.database import init_db
from app.api.v1.router import api_router
from app.middleware.tenant_middleware import TenantMiddleware
from app.middleware.auth_middleware import get_current_tenant


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application"""
    # Initialisation au démarrage
    await init_db()
    yield
    # Nettoyage à l'arrêt (si nécessaire)


app = FastAPI(
    title="Parcel API",
    description="SaaS e-commerce API-first pour recommandations de produits",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware multi-tenant
app.add_middleware(TenantMiddleware)

# Routers
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "parcel-api"}


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Parcel API - Multi-Tenant E-commerce Recommendations",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
