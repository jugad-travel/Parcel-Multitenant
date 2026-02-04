"""
Service pour générer les embeddings de produits
Utilise OpenAI pour créer les vecteurs d'embeddings
"""
from typing import List, Dict, Any
import openai
from app.core.config import settings


class EmbeddingService:
    """Service pour générer les embeddings de texte"""
    
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY n'est pas configuré")
        
        openai.api_key = settings.OPENAI_API_KEY
        self.model = "text-embedding-3-small"  # Modèle OpenAI pour embeddings
        self.dimension = settings.PINECONE_DIMENSION
    
    async def generate_product_embedding(
        self,
        product: Dict[str, Any]
    ) -> List[float]:
        """
        Génère un embedding pour un produit en combinant
        titre, description, catégorie et tags
        """
        # Construire le texte à encoder
        text_parts = []
        
        if product.get("title"):
            text_parts.append(product["title"])
        
        if product.get("description"):
            text_parts.append(product["description"][:500])  # Limiter la longueur
        
        if product.get("category"):
            text_parts.append(f"Catégorie: {product['category']}")
        
        if product.get("tags"):
            tags_str = ", ".join(product["tags"][:10])  # Limiter à 10 tags
            text_parts.append(f"Tags: {tags_str}")
        
        text_to_embed = " | ".join(text_parts)
        
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            response = await client.embeddings.create(
                model=self.model,
                input=text_to_embed,
                dimensions=self.dimension
            )
            
            return response.data[0].embedding
        except Exception as e:
            raise Exception(f"Erreur lors de la génération d'embedding: {str(e)}")
    
    async def generate_batch_embeddings(
        self,
        products: List[Dict[str, Any]],
        batch_size: int = 100
    ) -> List[List[float]]:
        """
        Génère des embeddings en batch pour plusieurs produits
        """
        embeddings = []
        
        for i in range(0, len(products), batch_size):
            batch = products[i:i + batch_size]
            batch_texts = []
            
            for product in batch:
                text_parts = []
                if product.get("title"):
                    text_parts.append(product["title"])
                if product.get("description"):
                    text_parts.append(product["description"][:500])
                if product.get("category"):
                    text_parts.append(f"Catégorie: {product['category']}")
                batch_texts.append(" | ".join(text_parts))
            
            try:
                from openai import AsyncOpenAI
                client = AsyncOpenAI(api_key=openai.api_key)
                response = await client.embeddings.create(
                    model=self.model,
                    input=batch_texts,
                    dimensions=self.dimension
                )
                
                batch_embeddings = [item.embedding for item in response.data]
                embeddings.extend(batch_embeddings)
            except Exception as e:
                # En cas d'erreur, ajouter des embeddings vides
                embeddings.extend([[]] * len(batch))
        
        return embeddings
