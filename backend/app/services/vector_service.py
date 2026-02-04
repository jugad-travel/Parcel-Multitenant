"""
Service pour la gestion de la base vectorielle (Pinecone)
Gestion des embeddings avec isolation par tenant via namespaces
"""
from typing import List, Optional, Dict, Any
import pinecone
from pinecone import Pinecone, ServerlessSpec
import numpy as np

from app.core.config import settings
from app.models.product import Product


class VectorService:
    """Service pour gérer les embeddings dans Pinecone avec multi-tenancy"""
    
    def __init__(self):
        if not settings.PINECONE_API_KEY:
            raise ValueError("PINECONE_API_KEY n'est pas configuré")
        
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index_name = settings.PINECONE_INDEX_NAME
        self.dimension = settings.PINECONE_DIMENSION
        
        # Initialiser l'index s'il n'existe pas
        self._ensure_index()
    
    def _ensure_index(self):
        """Crée l'index Pinecone s'il n'existe pas"""
        existing_indexes = [idx.name for idx in self.pc.list_indexes()]
        
        if self.index_name not in existing_indexes:
            self.pc.create_index(
                name=self.index_name,
                dimension=self.dimension,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region=settings.PINECONE_ENVIRONMENT
                )
            )
    
    def _get_namespace(self, tenant_id: str) -> str:
        """
        Retourne le namespace Pinecone pour un tenant.
        Les namespaces permettent l'isolation complète des données par tenant.
        """
        return f"tenant_{tenant_id}"
    
    def upsert_product_embedding(
        self,
        tenant_id: str,
        product_id: str,
        embedding: List[float],
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        """
        Insère ou met à jour l'embedding d'un produit dans Pinecone.
        Le namespace garantit l'isolation par tenant.
        """
        namespace = self._get_namespace(tenant_id)
        index = self.pc.Index(self.index_name)
        
        # Préparer les métadonnées
        vector_metadata = {
            "product_id": str(product_id),
            "tenant_id": tenant_id,
            **(metadata or {})
        }
        
        # Upsert dans le namespace du tenant
        index.upsert(
            vectors=[{
                "id": f"{tenant_id}_{product_id}",
                "values": embedding,
                "metadata": vector_metadata
            }],
            namespace=namespace
        )
        
        return True
    
    def search_similar_products(
        self,
        tenant_id: str,
        query_embedding: List[float],
        top_k: int = 10,
        filter_metadata: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """
        Recherche des produits similaires dans le namespace du tenant.
        Retourne les produits les plus similaires avec leurs scores.
        """
        namespace = self._get_namespace(tenant_id)
        index = self.pc.Index(self.index_name)
        
        # Construire le filtre
        filter_dict = {"tenant_id": tenant_id}
        if filter_metadata:
            filter_dict.update(filter_metadata)
        
        # Recherche dans le namespace du tenant uniquement
        results = index.query(
            namespace=namespace,
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True,
            filter=filter_dict
        )
        
        # Formater les résultats
        similar_products = []
        for match in results.matches:
            similar_products.append({
                "product_id": match.metadata.get("product_id"),
                "score": match.score,
                "metadata": match.metadata
            })
        
        return similar_products
    
    def delete_product_embedding(
        self,
        tenant_id: str,
        product_id: str
    ) -> bool:
        """Supprime l'embedding d'un produit"""
        namespace = self._get_namespace(tenant_id)
        index = self.pc.Index(self.index_name)
        
        index.delete(
            ids=[f"{tenant_id}_{product_id}"],
            namespace=namespace
        )
        
        return True
    
    def get_index_stats(self, tenant_id: str) -> Dict[str, Any]:
        """Retourne les statistiques de l'index pour un tenant"""
        namespace = self._get_namespace(tenant_id)
        index = self.pc.Index(self.index_name)
        
        stats = index.describe_index_stats()
        namespace_stats = stats.get("namespaces", {}).get(namespace, {})
        
        return {
            "tenant_id": tenant_id,
            "namespace": namespace,
            "vector_count": namespace_stats.get("vector_count", 0),
            "dimension": self.dimension
        }
