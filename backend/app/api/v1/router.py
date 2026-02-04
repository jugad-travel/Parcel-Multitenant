"""
Router principal pour l'API v1
"""
from fastapi import APIRouter

from app.api.v1.endpoints import recommendations, products, tenants, health

api_router = APIRouter()

# Inclure les routers des différents endpoints
api_router.include_router(health.router, prefix="/health", tags=["health"])
api_router.include_router(tenants.router, prefix="/tenants", tags=["tenants"])
api_router.include_router(products.router, prefix="/products", tags=["products"])
api_router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
