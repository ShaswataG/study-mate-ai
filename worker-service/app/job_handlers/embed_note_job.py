# worker-service/app/job_handlers/embed_note_job.py

import asyncio
from uuid import UUID
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db_session
from app.models.note_model import Note
from app.models.note_embedding_model import NoteEmbedding
from app.adapters.embedding_adapter import EmbeddingProvider
from app.repositories.note_embedding_repository import NoteEmbeddingRepository
from app.adapters.vectorstore_adapter import VectorStoreAdapter
from app.repositories.note_context_repository import NoteContextRepository
# If you implement note_context pre-search, import NoteContext + repository

logger = logging.getLogger(__name__)

async def handle_embed_note_job(payload: dict):
    """
    Job handler for job_type = "EMBED_NOTE".
    Payload example:
      { "note_id": "<uuid>", "user_id": "<uuid>", "content_item_id": "<uuid>" }
    """
    try:
        note_id = UUID(payload["note_id"])
        content_item_id = UUID(payload["content_item_id"])
        # user_id may be used for auditing/logging if needed
        # user_id = UUID(payload["user_id"])
    except Exception as e:
        logger.error(f"Invalid payload for EMBED_NOTE: {payload} – error: {e}")
        return

    # 1. Fetch note text from DB
    async with get_db_session() as session:
        note: Note = await session.get(Note, note_id)
        if note is None:
            logger.error(f"Note not found for id {note_id}")
            return
        note_text = note.text

    # 2. Compute embedding
    embedding_provider = EmbeddingProvider()
    try:
        embedding_vector = await embedding_provider.embed_text(note_text)
    except Exception as e:
        logger.error(f"Embedding failed for note {note_id}: {e}")
        # Optionally update embedding status to 'error'
        async with get_db_session() as session:
            repo = NoteEmbeddingRepository(session)
            await repo.create_or_update_embedding(note_id=note_id,
                                                  embedding_vector=None,
                                                  status="error")
        return

    # 3. Persist embedding
    async with get_db_session() as session:
        repo = NoteEmbeddingRepository(session)
        await repo.create_or_update_embedding(
            note_id=note_id,
            embedding_vector=embedding_vector,
            status="ready"
        )

    # 4. (Optional) Pre-search context for note
    vectorstore = VectorStoreAdapter(session=session)
    chunks = await vectorstore.search(content_item_id=content_item_id, query_embedding=embedding_vector, k=5)
    context_repo = NoteContextRepository(session)
    await context_repo.store_context_chunks(note_id=note_id, context_chunks=chunks)


    logger.info(f"EMBED_NOTE job completed for note_id {note_id}")
