# worker-service/app/repositories/note_embedding_repository.py

import uuid
from datetime import datetime
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from app.models import NoteEmbedding  # define model similarly in worker-service

class NoteEmbeddingRepository:
    """Repository for note embedding storage (worker side)."""

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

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
