#!/usr/bin/env python3
"""
Script pour créer un nouveau tenant dans la base de données
Usage: python scripts/create_tenant.py --tenant-id "shop_123" --name "Ma Boutique"
"""
import argparse
import sys
from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine
from app.models.tenant import Tenant
from app.core.database import Base

def create_tenant(tenant_id: str, name: str, domain: str = None, subdomain: str = None, plan: str = "free"):
    """Crée un nouveau tenant"""
    Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    try:
        # Vérifier si le tenant existe déjà
        existing = db.query(Tenant).filter(Tenant.tenant_id == tenant_id).first()
        if existing:
            print(f"❌ Tenant '{tenant_id}' existe déjà")
            return False
        
        # Créer le tenant
        tenant = Tenant(
            tenant_id=tenant_id,
            name=name,
            domain=domain,
            subdomain=subdomain,
            plan=plan,
            is_active=True
        )
        
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
        
        print(f"✅ Tenant créé avec succès:")
        print(f"   - ID: {tenant.id}")
        print(f"   - Tenant ID: {tenant.tenant_id}")
        print(f"   - Name: {tenant.name}")
        print(f"   - Plan: {tenant.plan}")
        
        return True
    except Exception as e:
        db.rollback()
        print(f"❌ Erreur lors de la création du tenant: {str(e)}")
        return False
    finally:
        db.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Créer un nouveau tenant")
    parser.add_argument("--tenant-id", required=True, help="ID unique du tenant")
    parser.add_argument("--name", required=True, help="Nom du tenant")
    parser.add_argument("--domain", help="Domaine vérifié (optionnel)")
    parser.add_argument("--subdomain", help="Subdomain (optionnel)")
    parser.add_argument("--plan", default="free", choices=["free", "pro", "enterprise"], help="Plan du tenant")
    
    args = parser.parse_args()
    
    success = create_tenant(
        tenant_id=args.tenant_id,
        name=args.name,
        domain=args.domain,
        subdomain=args.subdomain,
        plan=args.plan
    )
    
    sys.exit(0 if success else 1)
