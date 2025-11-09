# worker-service/app/repositories/content_item_repository.py

from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.content_item_model import ContentItem

class ContentItemRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, content_item_id: UUID) -> ContentItem:
        return await self.session.get(ContentItem, content_item_id)
