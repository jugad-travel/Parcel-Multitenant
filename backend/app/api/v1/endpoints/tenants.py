"""
Endpoints pour la gestion des tenants
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.core.database import get_db
from app.middleware.auth_middleware import get_current_tenant
from app.models.tenant import Tenant, UserTenant

router = APIRouter()


class TenantResponse(BaseModel):
    """Réponse avec les informations d'un tenant"""
    id: str
    tenant_id: str
    name: str
    domain: Optional[str]
    subdomain: Optional[str]
    plan: str
    is_active: bool


@router.get("/me", response_model=TenantResponse)
async def get_current_tenant_info(
    db: Session = Depends(get_db),
    tenant_info: dict = Depends(get_current_tenant)
):
    """Récupérer les informations du tenant actuel"""
    tenant_id = tenant_info["tenant_id"]
    
    tenant = db.query(Tenant).filter(Tenant.tenant_id == tenant_id).first()
    
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant non trouvé")
    
    return TenantResponse(
        id=str(tenant.id),
        tenant_id=tenant.tenant_id,
        name=tenant.name,
        domain=tenant.domain,
        subdomain=tenant.subdomain,
        plan=tenant.plan,
        is_active=tenant.is_active
    )
