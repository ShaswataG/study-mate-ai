from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.content_item_model import ContentItem
from datetime import datetime

class ContentItemRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, content_item_id: UUID) -> ContentItem:
        return await self.session.get(ContentItem, content_item_id)
    
    async def update_status(self, content_item_id: UUID, status: str) -> None:
        """
        Update the status field for the given content_item.
        """
        stmt = (
            update(ContentItem)
            .where(ContentItem.id == content_item_id)
            .values(status=status, updated_at=datetime.utcnow())
        )
        await self.session.execute(stmt)
        await self.session.commit()