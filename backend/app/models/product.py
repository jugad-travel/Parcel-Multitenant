"""
Modèles pour les produits e-commerce
"""
from sqlalchemy import Column, String, Text, Numeric, Integer, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from app.core.database import Base


class Product(Base):
    """Modèle Product - Produits des boutiques e-commerce"""
    __tablename__ = "products"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), nullable=False, index=True)  # Clé de partition multi-tenant
    
    # Identifiants externes (Shopify, PrestaShop, etc.)
    external_id = Column(String(255), nullable=True, index=True)
    external_source = Column(String(50), nullable=True)  # shopify, prestashop, woocommerce
    
    # Informations produit
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    sku = Column(String(100), nullable=True, index=True)
    price = Column(Numeric(10, 2), nullable=True)
    compare_at_price = Column(Numeric(10, 2), nullable=True)
    
    # Métadonnées
    category = Column(String(255), nullable=True)
    tags = Column(JSON, nullable=True)  # Array de tags
    images = Column(JSON, nullable=True)  # Array d'URLs d'images
    variants = Column(JSON, nullable=True)  # Variantes du produit
    
    # Embedding vectoriel
    embedding_id = Column(String(255), nullable=True)  # ID dans Pinecone
    embedding_updated_at = Column(DateTime(timezone=True), nullable=True)
    
    # Statistiques
    view_count = Column(Integer, default=0)
    click_count = Column(Integer, default=0)
    purchase_count = Column(Integer, default=0)
    
    # Statut
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    synced_at = Column(DateTime(timezone=True), nullable=True)  # Dernière sync depuis CMS
    
    def __repr__(self):
        return f"<Product(id='{self.id}', tenant_id='{self.tenant_id}', title='{self.title[:50]}')>"


class ProductRecommendation(Base):
    """Historique des recommandations de produits"""
    __tablename__ = "product_recommendations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(String(100), nullable=False, index=True)
    
    # Produit source
    source_product_id = Column(UUID(as_uuid=True), ForeignKey("products.id"), nullable=True)
    
    # Produits recommandés
    recommended_product_ids = Column(JSON, nullable=False)  # Array d'IDs de produits
    
    # Métadonnées de la recommandation
    context = Column(JSON, nullable=True)  # Contexte (page, catégorie, etc.)
    algorithm = Column(String(50), nullable=True)  # embedding, collaborative, etc.
    scores = Column(JSON, nullable=True)  # Scores de similarité
    
    # Statistiques
    displayed_count = Column(Integer, default=0)
    clicked_count = Column(Integer, default=0)
    converted_count = Column(Integer, default=0)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
