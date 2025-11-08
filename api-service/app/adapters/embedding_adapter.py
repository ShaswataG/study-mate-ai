# app/adapters/embedding_provider.py
from typing import List, Sequence
import random
import math
from app.config import settings
from abc import ABC, abstractmethod

class EmbeddingProvider(ABC):
    """Abstract interface for embedding provider."""
    
    @abstractmethod
    async def embed_query(self, text: str) -> List[float]:
        """Embed a single query text and return vector."""
        pass
    
    @abstractmethod
    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed multiple texts in batch and return list of vectors."""
        pass


class OpenAIEmbeddingProvider(EmbeddingProvider):
    def __init__(self, api_key: str, model: str):
        self.api_key = api_key
        self.model = model

    async def embed_query(self, text: str) -> List[float]:
        # TODO: call provider API, return vector
        return []

    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        # TODO: call provider API batch, return list of vectors
        return []
