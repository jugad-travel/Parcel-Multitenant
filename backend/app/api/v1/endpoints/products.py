"""
Endpoints pour la gestion des produits
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from uuid import UUID

from app.core.database import get_db
from app.middleware.auth_middleware import get_current_tenant
from app.models.product import Product
from app.services.vector_service import VectorService
from app.services.embedding_service import EmbeddingService
from sqlalchemy import and_

router = APIRouter()


class ProductCreate(BaseModel):
    """Modèle pour créer un produit"""
    external_id: Optional[str] = None
    external_source: Optional[str] = None
    title: str
    description: Optional[str] = None
    sku: Optional[str] = None
    price: Optional[float] = None
    compare_at_price: Optional[float] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    images: Optional[List[str]] = None
    variants: Optional[dict] = None


class ProductResponse(BaseModel):
    """Réponse avec les détails d'un produit"""
    id: str
    tenant_id: str
    title: str
    description: Optional[str]
    price: Optional[float]
    category: Optional[str]
    tags: Optional[List[str]]
    images: Optional[List[str]]


@router.post("/", response_model=ProductResponse)
async def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db),
    tenant_info: dict = Depends(get_current_tenant)
):
    """Créer un nouveau produit et générer son embedding"""
    tenant_id = tenant_info["tenant_id"]
    
    # Créer le produit en base
    db_product = Product(
        tenant_id=tenant_id,
        external_id=product.external_id,
        external_source=product.external_source,
        title=product.title,
        description=product.description,
        sku=product.sku,
        price=product.price,
        compare_at_price=product.compare_at_price,
        category=product.category,
        tags=product.tags,
        images=product.images,
        variants=product.variants
    )
    
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    
    # Générer et stocker l'embedding
    try:
        embedding_service = EmbeddingService()
        vector_service = VectorService()
        
        product_dict = {
            "title": db_product.title,
            "description": db_product.description,
            "category": db_product.category,
            "tags": db_product.tags or []
        }
        
        embedding = await embedding_service.generate_product_embedding(product_dict)
        
        vector_service.upsert_product_embedding(
            tenant_id=tenant_id,
            product_id=str(db_product.id),
            embedding=embedding,
            metadata={
                "title": db_product.title,
                "category": db_product.category,
                "price": float(db_product.price) if db_product.price else None
            }
        )
        
        # Mettre à jour le produit avec l'embedding_id
        db_product.embedding_id = f"{tenant_id}_{db_product.id}"
        db.commit()
    except Exception as e:
        # Log l'erreur mais ne bloque pas la création du produit
        print(f"Erreur lors de la génération d'embedding: {str(e)}")
    
    return ProductResponse(
        id=str(db_product.id),
        tenant_id=db_product.tenant_id,
        title=db_product.title,
        description=db_product.description,
        price=float(db_product.price) if db_product.price else None,
        category=db_product.category,
        tags=db_product.tags,
        images=db_product.images
    )


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: UUID,
    db: Session = Depends(get_db),
    tenant_info: dict = Depends(get_current_tenant)
):
    """Récupérer un produit par ID"""
    tenant_id = tenant_info["tenant_id"]
    
    product = db.query(Product).filter(
        and_(
            Product.id == product_id,
            Product.tenant_id == tenant_id
        )
    ).first()
    
    if not product:
        raise HTTPException(status_code=404, detail="Produit non trouvé")
    
    return ProductResponse(
        id=str(product.id),
        tenant_id=product.tenant_id,
        title=product.title,
        description=product.description,
        price=float(product.price) if product.price else None,
        category=product.category,
        tags=product.tags,
        images=product.images
    )


@router.get("/", response_model=List[ProductResponse])
async def list_products(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    tenant_info: dict = Depends(get_current_tenant)
):
    """Lister les produits d'un tenant"""
    tenant_id = tenant_info["tenant_id"]
    
    query = db.query(Product).filter(Product.tenant_id == tenant_id)
    
    if category:
        query = query.filter(Product.category == category)
    
    products = query.offset(skip).limit(limit).all()
    
    return [
        ProductResponse(
            id=str(p.id),
            tenant_id=p.tenant_id,
            title=p.title,
            description=p.description,
            price=float(p.price) if p.price else None,
            category=p.category,
            tags=p.tags,
            images=p.images
        )
        for p in products
    ]


@router.post("/batch-sync")
async def batch_sync_products(
    products: List[ProductCreate],
    db: Session = Depends(get_db),
    tenant_info: dict = Depends(get_current_tenant)
):
    """Synchroniser plusieurs produits en batch (pour webhooks CMS)"""
    tenant_id = tenant_info["tenant_id"]
    embedding_service = EmbeddingService()
    vector_service = VectorService()
    
    created_products = []
    
    for product_data in products:
        # Vérifier si le produit existe déjà (par external_id)
        existing = None
        if product_data.external_id:
            existing = db.query(Product).filter(
                and_(
                    Product.external_id == product_data.external_id,
                    Product.tenant_id == tenant_id
                )
            ).first()
        
        if existing:
            # Mettre à jour le produit existant
            existing.title = product_data.title
            existing.description = product_data.description
            existing.price = product_data.price
            existing.category = product_data.category
            existing.tags = product_data.tags
            existing.images = product_data.images
            db_product = existing
        else:
            # Créer un nouveau produit
            db_product = Product(
                tenant_id=tenant_id,
                external_id=product_data.external_id,
                external_source=product_data.external_source,
                title=product_data.title,
                description=product_data.description,
                price=product_data.price,
                category=product_data.category,
                tags=product_data.tags,
                images=product_data.images
            )
            db.add(db_product)
        
        db.commit()
        db.refresh(db_product)
        
        # Générer l'embedding
        try:
            product_dict = {
                "title": db_product.title,
                "description": db_product.description,
                "category": db_product.category,
                "tags": db_product.tags or []
            }
            
            embedding = await embedding_service.generate_product_embedding(product_dict)
            vector_service.upsert_product_embedding(
                tenant_id=tenant_id,
                product_id=str(db_product.id),
                embedding=embedding,
                metadata={
                    "title": db_product.title,
                    "category": db_product.category
                }
            )
        except Exception as e:
            print(f"Erreur embedding pour produit {db_product.id}: {str(e)}")
        
        created_products.append(str(db_product.id))
    
    return {
        "synced_count": len(created_products),
        "product_ids": created_products
    }
