# api-service/app/repositories/note_analysis_repository.py

import uuid
from datetime import datetime
from typing import Optional, List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from app.models.note_analysis_model import NoteAnalysis

class NoteAnalysisRepository:
    """Repository for managing note analysis results."""

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session

    async def create_note_analysis(
        self,
        note_id: uuid.UUID,
        user_id: uuid.UUID,
        content_item_id: Optional[uuid.UUID],
        score: float,
        summary: Optional[str],
        weak_topics: Optional[List[dict]],
        suggestions: Optional[List[dict]],
        model_meta: Optional[dict]
    ) -> NoteAnalysis:
        """
        Inserts a new note analysis record into the database.
        """
        analysis = NoteAnalysis(
            note_id=note_id,
            user_id=user_id,
            content_item_id=content_item_id,
            score=score,
            summary=summary,
            weak_topics=weak_topics or [],
            suggestions=suggestions or [],
            model_meta=model_meta or {},
            created_at=datetime.utcnow()
        )

        self.db_session.add(analysis)
        await self.db_session.commit()
        await self.db_session.refresh(analysis)
        return analysis

    # Optionally add read/delete methods if you anticipate needing them:
    async def get_analysis_by_note_id(
        self, note_id: uuid.UUID
    ) -> Optional[NoteAnalysis]:
        result = await self.db_session.execute(
            select(NoteAnalysis)
            .where(NoteAnalysis.note_id == note_id)
            .order_by(NoteAnalysis.created_at.desc())
        )
        return result.scalars().first()

    async def delete_analysis_by_note_id(
        self, note_id: uuid.UUID
    ) -> int:
        result = await self.db_session.execute(
            delete(NoteAnalysis)
            .where(NoteAnalysis.note_id == note_id)
        )
        await self.db_session.commit()
        return result.rowcount
