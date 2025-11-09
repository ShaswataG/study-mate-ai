# worker-service/app/repositories/chunk_repository.py

from uuid import UUID
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.chunk_model import Chunk

class ChunkRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def upsert_chunk(
        self,
        content_item_id: UUID,
        chunk_index: int,
        text: str,
        embedding: List[float],
        metadata: dict
    ):
        # Example stub: you may use insert or update if already exists
        obj = Chunk(
            content_item_id=content_item_id,
            chunk_index=chunk_index,
            text=text,
            embedding=embedding,
            metadata=metadata
        )
        self.session.add(obj)
        await self.session.commit()
