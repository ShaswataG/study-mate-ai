from uuid import UUID
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.note_model import Note

class NoteRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_note(
            self,
            user_id: UUID,
            content_item_id: UUID,
            title: str,
            text: str,
            meta: dict = None
        ) -> Note:
        note = Note(
            user_id=user_id,
            content_item_id=content_item_id,
            title=title,
            text=text,
            meta=meta or {},
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.session.add(note)
        await self.session.commit()
        await self.session.refresh(note)
        return note

    async def get_note_by_id(self, note_id: UUID) -> Note:
        return await self.session.get(Note, note_id)
