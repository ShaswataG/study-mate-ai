# api-service/app/repositories/note_embedding_repository.py

import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.note_embedding_model import NoteEmbedding  # you’ll need to define this model

class NoteEmbeddingRepository:
    """Repository for storing/fetching note embeddings."""

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def get_embedding(
        self, note_id: uuid.UUID
    ) -> Optional[dict]:
        result = await self.db_session.execute(
            select(NoteEmbedding).where(NoteEmbedding.note_id == note_id).order_by(NoteEmbedding.updated_at.desc())
        )
        embedding_row = result.scalars().first()
        if embedding_row:
            return {
                "embedding": embedding_row.embedding,
                "status": embedding_row.status,
                "updated_at": embedding_row.updated_at
            }
        return None

    async def create_or_update_embedding(
        self,
        note_id: uuid.UUID,
        embedding_vector: List[float],
        status: str = "ready"
    ) -> None:
    
        obj = NoteEmbedding(
            note_id=note_id,
            embedding=embedding_vector,
            status=status,
            updated_at=datetime.utcnow()
        )
        self.db_session.add(obj)
        await self.db_session.commit()
