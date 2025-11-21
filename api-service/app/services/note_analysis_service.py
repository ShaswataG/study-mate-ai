# api-service/app/services/note_analysis_service.py

import uuid
from typing import Optional, List
from datetime import datetime
import json

from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.note_embedding_repository import NoteEmbeddingRepository
from app.repositories.note_analysis_repository import NoteAnalysisRepository
from app.repositories.note_context_repository import NoteContextRepository
from app.adapters.embedding_adapter import EmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter
from app.adapters.llm_adapter import LLMProvider
from app.schemas.api import NoteAnalysisRequest, NoteAnalysisResponse
import logging
from app.adapters.job_queue_adapter import JobQueueAdapter

logger = logging.getLogger(__name__)

class NoteAnalysisService:
    def __init__(
        self,
        db_session: AsyncSession,
        embedding_provider: EmbeddingProvider,
        vectorstore_adapter: VectorStoreAdapter,
        llm_provider: LLMProvider,
        note_embedding_repository: NoteEmbeddingRepository,
        note_context_repository: NoteContextRepository,
        note_analysis_repository: NoteAnalysisRepository,
        job_queue_adapter: JobQueueAdapter
    ):
        self.db_session = db_session
        self.embedding_provider = embedding_provider
        self.vectorstore_adapter = vectorstore_adapter
        self.llm_provider = llm_provider
        self.note_embedding_repo = note_embedding_repository
        self.note_context_repo = note_context_repository
        self.note_analysis_repo = note_analysis_repository
        self.job_queue = job_queue_adapter

    async def enqueue_note_embedding(self, note_id: uuid.UUID, user_id: uuid.UUID, content_item_id: uuid.UUID) -> None:
        """Enqueue background job to compute embedding and optionally context."""
        try:
            await self.job_queue.enqueue(
                job_type="EMBED_NOTE",
                payload={
                    "note_id": str(note_id),
                    "user_id": str(user_id),
                    "content_item_id": str(content_item_id)
                }
            )
            logger.info(f"Note embedding job enqueued for note_id: {note_id}")
        except Exception as e:
            logger.error(f"Failed to enqueue note embedding job for note_id {note_id}: {e}")
            raise

    async def analyze_and_store(
        self,
        request: NoteAnalysisRequest,
        user_id: uuid.UUID
    ) -> NoteAnalysisResponse:
        note_id = request.note_id
        content_item_id = request.content_item_id

        # 1. Check if embedding already exists
        try:
            embedding_record = await self.note_embedding_repo.get_embedding(note_id=note_id)
        except Exception as e:
            logger.error(f"Failed to retrieve embedding for note_id {note_id}: {e}")
            raise
        
        if not embedding_record or embedding_record["status"] != "ready":
            # Embedding not ready => we could either:
            # a) compute synchronously
            # b) enqueue background embedding and return "pending"
            # Here we enqueue and return pending
            await self.enqueue_note_embedding(note_id, user_id, content_item_id)
            # Return pending status response (HTTP 202)
            return NoteAnalysisResponse(
                analysis_id=None,
                note_id=str(note_id),
                score=None,
                summary=None,
                weak_topics=[],
                suggestions=[],
                model_meta={},
                status="pending"
            )

        # 2. Embedding exists => proceed
        note_embedding = embedding_record["embedding"]

        # 3. Retrieve relevant chunks
        try:
            chunks = await self.vectorstore_adapter.search(
                content_item_id=content_item_id,
                query_embedding=note_embedding,
                k=request.top_k or 5
            )
            chunk_texts = [c["text"] for c in chunks]
        except Exception as e:
            logger.error(f"Failed to search vectors for note_id {note_id}: {e}")
            raise

        # 4. Build prompt and call LLM
        prompt = self._build_prompt(request.note_text, chunk_texts)
        try:
            llm_result = await self.llm_provider.generate(prompt=prompt, **request.options or {})
        except Exception as e:
            logger.error(f"LLM generation failed for note_id {note_id}: {e}")
            raise
        answer_text = llm_result.answer
        model_meta = llm_result.meta

        # 5. Parse & validate (assuming LLM returns JSON string)
        try:
            answer_data = json.loads(answer_text) if isinstance(answer_text, str) else answer_text
            score = float(answer_data.get("score", 0))
            summary = answer_data.get("summary", "")
            weak_topics = answer_data.get("weak_topics", [])
            suggestions = answer_data.get("suggestions", [])
        except Exception as e:
            logger.error(f"LLM output invalid: {e}")
            raise ValueError("LLM returned invalid note analysis format")

        # 6. Persist analysis
        try:
            analysis = await self.note_analysis_repo.create_note_analysis(
                note_id=note_id,
                user_id=user_id,
                content_item_id=content_item_id,
                score=score,
                summary=summary,
                weak_topics=weak_topics,
                suggestions=suggestions,
                model_meta=model_meta
            )
            logger.info(f"Note analysis persisted successfully for note_id: {note_id}")
        except Exception as e:
            logger.error(f"Failed to persist note analysis for note_id {note_id}: {e}")
            raise

        return NoteAnalysisResponse(
            analysis_id=analysis.id,
            note_id=note_id,
            score=analysis.score,
            summary=analysis.summary,
            weak_topics=analysis.weak_topics,
            suggestions=analysis.suggestions,
            model_meta=analysis.model_meta,
            created_at=analysis.created_at.isoformat(),
            status="completed"
        )

    def _build_prompt(self, note_text: str, chunk_texts: List[str]) -> str:
        context = "\n\n".join(chunk_texts)
        prompt = (
            "You are an educational assistant.\n"
            "The student has written this note:\n"
            f"\"{note_text}\"\n"
            "Here are relevant passages from the material:\n"
            f"{context}\n"
            "Now evaluate how accurate and clear that note is, provide:\n"
            "1) A score (0-100)\n"
            "2) A concise summary of the note\n"
            "3) Key topics the student misunderstood or missed (weak_topics)\n"
            "4) Suggestions for topics/resources to revisit\n"
            "Respond in JSON with keys: score, summary, weak_topics, suggestions."
        )
        return prompt
