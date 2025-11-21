# worker-service/app/repositories/note_context_repository.py

import uuid
import logging
from datetime import datetime
from typing import List, Dict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete
from app.models import NoteContext  # define model

logger = logging.getLogger(__name__)

class NoteContextRepository:
    """Repository for note context chunks storage (worker side)."""

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def store_context_chunks(
        self,
        note_id: uuid.UUID,
        context_chunks: List[Dict]
    ) -> None:
        try:
            await self.db_session.execute(
                delete(NoteContext).where(NoteContext.note_id == note_id)
            )
            for chunk in context_chunks:
                obj = NoteContext(
                    note_id=note_id,
                    chunk_id=chunk["id"],
                    metadata=chunk.get("metadata", {}),
                    created_at=datetime.utcnow()
                )
                self.db_session.add(obj)
            await self.db_session.commit()
            logger.info(f"Stored {len(context_chunks)} context chunks for note_id {note_id}")
        except Exception as e:
            logger.error(f"Failed to store context chunks for note_id {note_id}: {e}")
            await self.db_session.rollback()
            raise
