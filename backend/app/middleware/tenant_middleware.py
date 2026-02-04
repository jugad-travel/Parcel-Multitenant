"""
Middleware pour gérer le contexte multi-tenant
Extrait le tenant_id depuis les headers ou le JWT
"""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response
from typing import Callable

from app.core.database import set_tenant_context
from app.middleware.auth_middleware import decode_jwt_token


class TenantMiddleware(BaseHTTPMiddleware):
    """
    Middleware qui extrait et configure le tenant_id pour chaque requête.
    """
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        tenant_id = None
        
        # 1. Essayer d'extraire depuis le header X-Tenant-ID
        tenant_id = request.headers.get("X-Tenant-ID")
        
        # 2. Si pas de header, essayer depuis le JWT token
        if not tenant_id:
            auth_header = request.headers.get("Authorization")
            if auth_header and auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
                try:
                    payload = decode_jwt_token(token)
                    tenant_id = (
                        payload.get("tenant_id") or
                        payload.get("org_id") or
                        payload.get("organization_id") or
                        payload.get("o", {}).get("id")
                    )
                except Exception:
                    pass
        
        # Définir le tenant dans le contexte
        if tenant_id:
            set_tenant_context(tenant_id)
            request.state.tenant_id = tenant_id
        
        response = await call_next(request)
        return response
