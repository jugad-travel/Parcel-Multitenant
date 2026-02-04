"""
Service pour l'intégration avec les LLM (OpenAI)
Génération de descriptions personnalisées et scoring de produits
"""
from typing import List, Dict, Any, Optional
import openai
from functools import lru_cache
import hashlib
import json

from app.core.config import settings


class LLMService:
    """Service pour interagir avec les LLM avec cache"""
    
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY n'est pas configuré")
        
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.cache_enabled = settings.LLM_CACHE_ENABLED
    
    def _generate_cache_key(self, prompt: str, **kwargs) -> str:
        """Génère une clé de cache pour une requête LLM"""
        cache_data = {
            "prompt": prompt,
            "model": self.model,
            "temperature": self.temperature,
            **kwargs
        }
        cache_str = json.dumps(cache_data, sort_keys=True)
        return hashlib.md5(cache_str.encode()).hexdigest()
    
    async def generate_product_description(
        self,
        product_title: str,
        product_description: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        cache_key: Optional[str] = None
    ) -> str:
        """
        Génère une description personnalisée pour un produit
        en utilisant le LLM avec contexte tenant-specific
        """
        prompt = f"""Tu es un expert en e-commerce et marketing produit.
        
Produit: {product_title}
Description existante: {product_description or "Aucune"}

Contexte: {json.dumps(context or {}, ensure_ascii=False)}

Génère une description de produit optimisée pour la vente, engageante et qui met en valeur les bénéfices.
La description doit être concise (2-3 phrases maximum) et orientée conversion.
"""
        
        # TODO: Implémenter le cache Redis ici si nécessaire
        
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un expert en rédaction e-commerce."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=200
            )
            
            return response.choices[0].message.content.strip() if response.choices[0].message.content else ""
        except Exception as e:
            # Fallback en cas d'erreur
            return product_description or product_title
    
    async def score_product_relevance(
        self,
        product: Dict[str, Any],
        user_context: Dict[str, Any],
        query: Optional[str] = None
    ) -> float:
        """
        Score la pertinence d'un produit pour un utilisateur donné.
        Retourne un score entre 0 et 1.
        """
        prompt = f"""Évalue la pertinence de ce produit pour cet utilisateur.
        
Produit: {product.get('title', '')}
Catégorie: {product.get('category', 'N/A')}
Prix: {product.get('price', 'N/A')}

Contexte utilisateur: {json.dumps(user_context, ensure_ascii=False)}
Requête: {query or "Aucune requête spécifique"}

Retourne uniquement un score numérique entre 0 et 1 (1 = très pertinent, 0 = pas pertinent).
Format: 0.85
"""
        
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu es un système de scoring de pertinence produit."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Plus déterministe pour le scoring
                max_tokens=10
            )
            
            score_str = response.choices[0].message.content.strip() if response.choices[0].message.content else "0.5"
            score = float(score_str)
            return max(0.0, min(1.0, score))  # Clamp entre 0 et 1
        except Exception as e:
            # Score par défaut en cas d'erreur
            return 0.5
    
    async def generate_recommendation_reason(
        self,
        source_product: Dict[str, Any],
        recommended_product: Dict[str, Any],
        similarity_score: float
    ) -> str:
        """
        Génère une raison textuelle pour expliquer pourquoi ce produit est recommandé
        """
        prompt = f"""Explique pourquoi ce produit est recommandé à partir de ce produit.
        
Produit source: {source_product.get('title', '')}
Produit recommandé: {recommended_product.get('title', '')}
Score de similarité: {similarity_score:.2f}

Génère une phrase courte et engageante expliquant la recommandation.
Exemple: "Les clients qui ont aimé X ont aussi apprécié Y"
"""
        
        try:
            from openai import AsyncOpenAI
            client = AsyncOpenAI(api_key=openai.api_key)
            response = await client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Tu génères des raisons de recommandation produits."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.temperature,
                max_tokens=100
            )
            
            return response.choices[0].message.content.strip() if response.choices[0].message.content else "Produit recommandé pour vous"
        except Exception as e:
            return "Produit recommandé pour vous"
