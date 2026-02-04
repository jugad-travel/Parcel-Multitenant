"""
Middleware d'authentification JWT tenant-aware
"""
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from typing import Optional, Dict, Any

from app.core.config import settings
from app.core.database import tenant_context, set_tenant_context

security = HTTPBearer()


def decode_jwt_token(token: str) -> Dict[str, Any]:
    """Décode et valide un JWT token"""
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM]
        )
        return payload
    except JWTError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token invalide: {str(e)}"
        )


async def get_current_tenant(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    """Dependency qui extrait et valide le tenant depuis le JWT token"""
    token = credentials.credentials
    payload = decode_jwt_token(token)
    
    tenant_id = (
        payload.get("tenant_id") or
        payload.get("org_id") or
        payload.get("organization_id") or
        payload.get("o", {}).get("id")
    )
    
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Token ne contient pas d'information de tenant"
        )
    
    permissions = payload.get("perms", []) or payload.get("permissions", [])
    role = payload.get("role") or payload.get("o", {}).get("rol")
    
    set_tenant_context(tenant_id)
    request.state.tenant_id = tenant_id
    request.state.user_id = payload.get("sub") or payload.get("user_id")
    request.state.permissions = permissions
    request.state.role = role
    
    return {
        "tenant_id": tenant_id,
        "user_id": request.state.user_id,
        "permissions": permissions,
        "role": role,
        "payload": payload
    }


async def require_permission(permission: str):
    """Dependency factory pour vérifier une permission spécifique"""
    async def check_permission(
        tenant_info: Dict[str, Any] = Depends(get_current_tenant)
    ) -> Dict[str, Any]:
        permissions = tenant_info.get("permissions", [])
        if permission not in permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission requise: {permission}"
            )
        return tenant_info
    return check_permission
