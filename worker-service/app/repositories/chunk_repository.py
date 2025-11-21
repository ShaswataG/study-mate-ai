from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.chunk_model import Chunk
from typing import List
import logging

logger = logging.getLogger(__name__)

class ChunkRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def upsert_chunk(
        self, content_item_id: UUID, chunk_index: int,
        text: str, embedding: List[float], metadata: dict
    ):
        try:
            obj = Chunk(
                content_item_id=content_item_id,
                chunk_index=chunk_index,
                text=text,
                embedding=embedding,
                metadata=metadata
            )
            self.session.add(obj)
            await self.session.commit()
            logger.info(f"Chunk {chunk_index} persisted for content_item_id {content_item_id}")
        except Exception as e:
            logger.error(f"Failed to upsert chunk {chunk_index} for content_item_id {content_item_id}: {e}")
            await self.session.rollback()
            raise