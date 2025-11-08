# api-service/app/repositories/note_context_repository.py

import uuid
from datetime import datetime
from typing import List, Dict

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete
from app.models import NoteContext  # you’ll define this model

class NoteContextRepository:
    """Repository for storing context chunks for notes."""

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def store_context_chunks(
        self,
        note_id: uuid.UUID,
        context_chunks: List[Dict]
    ) -> None:
        # optionally delete existing context for note
        await self.db_session.execute(
            delete(NoteContext).where(NoteContext.note_id == note_id)
        )
        # insert new rows
        for chunk in context_chunks:
            obj = NoteContext(
                note_id=note_id,
                chunk_id=chunk["id"],
                metadata=chunk.get("metadata", {}),
                created_at=datetime.utcnow()
            )
            self.db_session.add(obj)
        await self.db_session.commit()
