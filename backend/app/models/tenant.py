"""
Modèles pour la gestion des tenants
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
import uuid

from app.core.database import Base


class Tenant(Base):
    """Modèle Tenant - Représente une organisation cliente"""
    __tablename__ = "tenants"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    domain = Column(String(255), unique=True, nullable=True)  # Domaine vérifié
    subdomain = Column(String(100), unique=True, nullable=True)
    
    # Configuration
    is_active = Column(Boolean, default=True, nullable=False)
    plan = Column(String(50), default="free")  # free, pro, enterprise
    settings = Column(Text, nullable=True)  # JSON settings
    
    # Métadonnées
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<Tenant(tenant_id='{self.tenant_id}', name='{self.name}')>"


class UserTenant(Base):
    """Table de mapping User <-> Tenant avec rôles"""
    __tablename__ = "user_tenants"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(String(255), nullable=False, index=True)
    tenant_id = Column(String(100), nullable=False, index=True)
    role = Column(String(50), nullable=False, default="member")
    is_active = Column(Boolean, default=True, nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        {"comment": "Mapping des utilisateurs aux tenants avec leurs rôles"}
    )
