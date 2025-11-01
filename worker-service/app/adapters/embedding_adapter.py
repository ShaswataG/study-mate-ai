# app/adapters/embedding_provider.py
from typing import List, Sequence
import random
import math
from app.config import settings

class EmbeddingProvider:
    async def embed_texts(self, texts: Sequence[str]) -> List[List[float]]:
        """Return embeddings for list of texts."""
        raise NotImplementedError

    async def embed_query(self, text: str) -> List[float]:
        raise NotImplementedError


class MockEmbeddingProvider(EmbeddingProvider):
    """Returns deterministic pseudo-random vectors for dev/testing."""

    def __init__(self, dim: int = None):
        self.dim = dim or settings.EMBEDDING_DIM

    async def embed_texts(self, texts: Sequence[str]):
        return [self._make_vec(t) for t in texts]

    async def embed_query(self, text: str):
        return self._make_vec(text)

    def _make_vec(self, text: str):
        # deterministic pseudo-randomish vector from text (not for production)
        seed = sum(ord(c) for c in text) % 100000
        rnd = random.Random(seed)
        vec = [math.sin(seed + i) for i in range(self.dim)]
        # normalize
        norm = math.sqrt(sum(x*x for x in vec)) or 1.0
        return [x / norm for x in vec]
