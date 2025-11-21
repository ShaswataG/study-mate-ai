from abc import ABC, abstractmethod
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

class BaseContentProcessingService(ABC):
    def __init__(self, session: AsyncSession):
        self.session = session

    @abstractmethod
    async def process(self, content_item_id: UUID):
        """
        Perform ingestion -> chunk -> embed for the content_item.
        """
        pass
