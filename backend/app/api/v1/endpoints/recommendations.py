"""
Endpoints pour les recommandations de produits
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel

from app.core.database import get_db
from app.middleware.auth_middleware import get_current_tenant
from app.services.vector_service import VectorService
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.models.product import Product, ProductRecommendation
from sqlalchemy import and_

router = APIRouter()


class RecommendationRequest(BaseModel):
    """Requête pour obtenir des recommandations"""
    product_id: Optional[str] = None
    query: Optional[str] = None
    context: Optional[dict] = None
    top_k: int = 10
    use_llm: bool = True


class RecommendationResponse(BaseModel):
    """Réponse avec les recommandations"""
    product_id: Optional[str]
    recommendations: List[dict]
    algorithm: str
    generated_reason: Optional[str] = None


@router.post("/", response_model=RecommendationResponse)
async def get_recommendations(
    request: RecommendationRequest,
    db: Session = Depends(get_db),
    tenant_info: dict = Depends(get_current_tenant)
):
    """
    Endpoint principal pour obtenir des recommandations de produits.
    Utilise les embeddings vectoriels et optionnellement le LLM.
    """
    tenant_id = tenant_info["tenant_id"]
    
    try:
        vector_service = VectorService()
        embedding_service = EmbeddingService()
        llm_service = LLMService() if request.use_llm else None
        
        # Cas 1: Recommandations basées sur un produit existant
        if request.product_id:
            # Récupérer le produit source
            source_product = db.query(Product).filter(
                and_(
                    Product.id == request.product_id,
                    Product.tenant_id == tenant_id
                )
            ).first()
            
            if not source_product:
                raise HTTPException(
                    status_code=404,
                    detail="Produit non trouvé"
                )
            
            # Générer l'embedding du produit source
            product_dict = {
                "title": source_product.title,
                "description": source_product.description,
                "category": source_product.category,
                "tags": source_product.tags or []
            }
            
            query_embedding = await embedding_service.generate_product_embedding(product_dict)
            
            # Rechercher des produits similaires
            similar_products = vector_service.search_similar_products(
                tenant_id=tenant_id,
                query_embedding=query_embedding,
                top_k=request.top_k + 1  # +1 car le produit source sera dans les résultats
            )
            
            # Filtrer le produit source et récupérer les détails
            recommendations = []
            for item in similar_products:
                if item["product_id"] != str(source_product.id):
                    product = db.query(Product).filter(
                        and_(
                            Product.id == item["product_id"],
                            Product.tenant_id == tenant_id
                        )
                    ).first()
                    
                    if product:
                        recommendations.append({
                            "product_id": str(product.id),
                            "title": product.title,
                            "price": float(product.price) if product.price else None,
                            "image": product.images[0] if product.images else None,
                            "similarity_score": item["score"],
                            "llm_score": None
                        })
            
            # Enrichir avec le LLM si demandé
            generated_reason = None
            if llm_service and recommendations:
                # Générer une raison de recommandation
                top_recommendation = recommendations[0]
                top_product = db.query(Product).filter(
                    Product.id == top_recommendation["product_id"]
                ).first()
                
                if top_product:
                    generated_reason = await llm_service.generate_recommendation_reason(
                        source_product={
                            "title": source_product.title,
                            "category": source_product.category
                        },
                        recommended_product={
                            "title": top_product.title,
                            "category": top_product.category
                        },
                        similarity_score=top_recommendation["similarity_score"]
                    )
                    
                    # Ajouter des scores LLM si nécessaire
                    for rec in recommendations[:3]:  # Top 3 seulement
                        rec_product = db.query(Product).filter(
                            Product.id == rec["product_id"]
                        ).first()
                        if rec_product:
                            llm_score = await llm_service.score_product_relevance(
                                product={
                                    "title": rec_product.title,
                                    "category": rec_product.category,
                                    "price": float(rec_product.price) if rec_product.price else None
                                },
                                user_context=request.context or {},
                                query=request.query
                            )
                            rec["llm_score"] = llm_score
            
            # Enregistrer la recommandation en base
            recommendation_record = ProductRecommendation(
                tenant_id=tenant_id,
                source_product_id=source_product.id,
                recommended_product_ids=[r["product_id"] for r in recommendations],
                context=request.context,
                algorithm="embedding_vector_search",
                scores={r["product_id"]: r["similarity_score"] for r in recommendations}
            )
            db.add(recommendation_record)
            db.commit()
            
            return RecommendationResponse(
                product_id=str(source_product.id),
                recommendations=recommendations[:request.top_k],
                algorithm="embedding_vector_search",
                generated_reason=generated_reason
            )
        
        # Cas 2: Recherche textuelle (query)
        elif request.query:
            # Générer l'embedding de la requête
            query_embedding = await embedding_service.generate_product_embedding({
                "title": request.query,
                "description": request.query
            })
            
            # Rechercher des produits similaires
            similar_products = vector_service.search_similar_products(
                tenant_id=tenant_id,
                query_embedding=query_embedding,
                top_k=request.top_k
            )
            
            # Récupérer les détails des produits
            recommendations = []
            for item in similar_products:
                product = db.query(Product).filter(
                    and_(
                        Product.id == item["product_id"],
                        Product.tenant_id == tenant_id
                    )
                ).first()
                
                if product:
                    recommendations.append({
                        "product_id": str(product.id),
                        "title": product.title,
                        "price": float(product.price) if product.price else None,
                        "image": product.images[0] if product.images else None,
                        "similarity_score": item["score"]
                    })
            
            return RecommendationResponse(
                product_id=None,
                recommendations=recommendations,
                algorithm="semantic_search",
                generated_reason=None
            )
        
        else:
            raise HTTPException(
                status_code=400,
                detail="product_id ou query requis"
            )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de la génération de recommandations: {str(e)}"
        )


@router.get("/stats")
async def get_recommendation_stats(
    db: Session = Depends(get_db),
    tenant_info: dict = Depends(get_current_tenant)
):
    """Statistiques des recommandations pour un tenant"""
    tenant_id = tenant_info["tenant_id"]
    
    stats = db.query(ProductRecommendation).filter(
        ProductRecommendation.tenant_id == tenant_id
    ).count()
    
    return {
        "tenant_id": tenant_id,
        "total_recommendations": stats
    }
