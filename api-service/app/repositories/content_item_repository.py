import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.content_item_model import ContentItem

class ContentItemRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_content_item(
        self,
        owner_id: uuid.UUID,
        type: str,
        file_url: Optional[str],
        youtube_url: Optional[str],
        status: str = "uploaded"
    ) -> ContentItem:
        item = ContentItem(
            owner_id=owner_id,
            type=type,
            file_url=file_url or "",  # Provide empty string for YouTube type
            youtube_video_id=youtube_url,
            status=status,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.session.add(item)
        await self.session.commit()
        await self.session.refresh(item)
        return item
