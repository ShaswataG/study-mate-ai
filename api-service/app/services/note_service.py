import logging
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db_session
from app.repositories.note_repository import NoteRepository
from app.schemas.api import NoteCreateRequest, NoteResponse
from fastapi import HTTPException, status

logger = logging.getLogger(__name__)

class NoteService:
    def __init__(self):
        pass

    async def create_note(
        self,
        user_id: UUID,
        request: NoteCreateRequest
    ) -> NoteResponse:
        logger.info(f"Creating note for user_id={user_id} content_item_id={request.content_item_id}")
        # Basic business validation: ensure user owns the content_item (optional)
        # e.g., call ContentItemRepository here to check ownership

        async with get_db_session() as session:
            repo = NoteRepository(session)
            try:
                note = await repo.create_note(
                    user_id=user_id,
                    content_item_id=request.content_item_id,
                    title=request.title,
                    text=request.text
                )
            except Exception as e:
                logger.error(f"Error creating note for user_id={user_id}: {e}")
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to create note"
                )

        logger.info(f"Note created successfully note_id={note.id} user_id={user_id}")
        return NoteResponse(
            note_id=note.id,
            content_item_id=note.content_item_id,
            title=note.title,
            text=note.text,
            created_at=note.created_at.isoformat(),
            updated_at=note.updated_at.isoformat() if note.updated_at else None
        )
