#!/usr/bin/env python3
"""
Script pour générer un JWT token de test pour un tenant
Usage: python scripts/generate_jwt.py --tenant-id "shop_123" --user-id "user_456"
"""
import argparse
from datetime import datetime, timedelta
from jose import jwt
from app.core.config import settings

def generate_jwt_token(tenant_id: str, user_id: str, permissions: list = None, role: str = "admin"):
    """Génère un JWT token pour un tenant"""
    payload = {
        "sub": user_id,
        "user_id": user_id,
        "tenant_id": tenant_id,
        "org_id": tenant_id,  # Alias pour compatibilité
        "role": role,
        "permissions": permissions or ["products:read", "products:write", "recommendations:read"],
        "perms": permissions or ["products:read", "products:write", "recommendations:read"],
        "iat": datetime.utcnow(),
        "exp": datetime.utcnow() + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    }
    
    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM
    )
    
    return token

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Générer un JWT token de test")
    parser.add_argument("--tenant-id", required=True, help="ID du tenant")
    parser.add_argument("--user-id", required=True, help="ID de l'utilisateur")
    parser.add_argument("--role", default="admin", help="Rôle de l'utilisateur")
    parser.add_argument("--permissions", nargs="+", help="Liste des permissions")
    
    args = parser.parse_args()
    
    token = generate_jwt_token(
        tenant_id=args.tenant_id,
        user_id=args.user_id,
        role=args.role,
        permissions=args.permissions
    )
    
    print("🔑 JWT Token généré:")
    print(token)
    print("\n💡 Utilisez ce token dans le header Authorization:")
    print(f"   Authorization: Bearer {token}")
