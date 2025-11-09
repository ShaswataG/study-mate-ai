# api-service/app/adapters/vectorstore_adapter.py

from abc import ABC, abstractmethod
from typing import List, Dict
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

class VectorStoreAdapter(ABC):
    """Abstract interface for vector store operations."""
    
    @abstractmethod
    async def search(self, content_item_id: UUID, query_embedding: List[float], k: int) -> List[Dict]:
        """
        Search for top-k chunks in the given content_item using the query embedding.
        Returns list of dicts: { "id": UUID, "text": str, "metadata": dict, "score": float }
        """
        pass

# Example stub implementation
class PostgresPgVectorAdapter(VectorStoreAdapter):
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def search(self, content_item_id, query_embedding, k: int) -> List[Dict]:
        # TODO: implement pgvector kNN search query using db_session
        return []
