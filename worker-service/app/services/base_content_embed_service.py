# worker-service/app/services/base_content_embed_service.py

from abc import ABC, abstractmethod
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

class BaseContentEmbedService(ABC):
    def __init__(self, session: AsyncSession):
        self.session = session

    @abstractmethod
    async def embed(self, content_item_id: UUID):
        """Ingest, chunk, embed and persist vectors for a content item."""
        pass
