from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.models.chat_model import Chat
from datetime import datetime
from typing import List, Optional
import uuid


class ChatRepository:
    """Repository for managing chat entries."""

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def create_chat(
        self,
        user_id: uuid.UUID,
        content_item_id: uuid.UUID,
        query: str,
        response: str,
        sources: Optional[list] = None,
        model_meta: Optional[dict] = None,
    ) -> Chat:
        """
        Insert a chat entry into the database.
        """
        chat = Chat(
            user_id=user_id,
            content_item_id=content_item_id,
            query=query,
            response=response,
            sources=sources or [],
            model_meta=model_meta or {},
            created_at=datetime.utcnow(),
        )

        self.db_session.add(chat)
        await self.db_session.commit()
        await self.db_session.refresh(chat)
        return chat

    async def get_chats_by_content_item(
        self, user_id: uuid.UUID, content_item_id: uuid.UUID
    ) -> List[Chat]:
        """
        Fetch all chat entries for a given user and content item.
        """
        result = await self.db_session.execute(
            select(Chat)
            .where(Chat.user_id == user_id)
            .where(Chat.content_item_id == content_item_id)
            .order_by(Chat.created_at.desc())
        )
        return result.scalars().all()

    async def get_recent_chats(self, user_id: uuid.UUID, limit: int = 10) -> List[Chat]:
        """
        Fetch recent chats by a user.
        """
        result = await self.db_session.execute(
            select(Chat)
            .where(Chat.user_id == user_id)
            .order_by(Chat.created_at.desc())
            .limit(limit)
        )
        return result.scalars().all()

    async def delete_chats_by_content_item(
        self, user_id: uuid.UUID, content_item_id: uuid.UUID
    ) -> int:
        """
        Delete all chats for a content item (returns deleted count).
        """
        result = await self.db_session.execute(
            delete(Chat)
            .where(Chat.user_id == user_id)
            .where(Chat.content_item_id == content_item_id)
        )
        await self.db_session.commit()
        return result.rowcount
