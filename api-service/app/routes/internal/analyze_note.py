# api-service/app/routes/internal/analyze_note.py

from fastapi import APIRouter, Depends, Header, HTTPException, status
from uuid import UUID
from typing import Optional

from app.schemas.api import NoteAnalysisRequest, NoteAnalysisResponse
from app.services.note_analysis_service import NoteAnalysisService
from app.db import get_db_session
from app.repositories.note_embedding_repository import NoteEmbeddingRepository
from app.repositories.note_context_repository import NoteContextRepository
from app.repositories.note_analysis_repository import NoteAnalysisRepository
from app.adapters.embedding_adapter import EmbeddingProvider, OpenAIEmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter, PostgresPgVectorAdapter
from app.adapters.llm_adapter import LLMProvider, OpenAILLMProvider
from app.adapters.job_queue_adapter import JobQueueAdapter
from app.utils.auth import verify_service_token

router = APIRouter(prefix="", tags=["note-analysis"])

async def get_note_analysis_service(db_session=Depends(get_db_session)) -> NoteAnalysisService:
    # TODO: Get API keys and models from config
    embedding_provider = OpenAIEmbeddingProvider(api_key="", model="text-embedding-ada-002")
    vectorstore_adapter = PostgresPgVectorAdapter(db_session=db_session)
    llm_provider = OpenAILLMProvider(api_key="", model="gpt-4")
    embedding_repo = NoteEmbeddingRepository(db_session=db_session)
    context_repo = NoteContextRepository(db_session=db_session)
    analysis_repo = NoteAnalysisRepository(db_session=db_session)
    job_queue = JobQueueAdapter()

    service = NoteAnalysisService(
        db_session=db_session,
        embedding_provider=embedding_provider,
        vectorstore_adapter=vectorstore_adapter,
        llm_provider=llm_provider,
        note_embedding_repository=embedding_repo,
        note_context_repository=context_repo,
        note_analysis_repository=analysis_repo,
        job_queue_adapter=job_queue
    )
    return service

@router.post("", response_model=NoteAnalysisResponse, status_code=status.HTTP_200_OK)
async def post_note_analysis(
    request: NoteAnalysisRequest,
    x_service_auth: str = Header(..., alias="X-Service-Auth"),
    x_user_id: UUID = Header(..., alias="X-User-Id"),
    service: NoteAnalysisService = Depends(get_note_analysis_service),
):
    verify_service_token(x_service_auth)

    result = await service.analyze_and_store(
        request=request,
        user_id=x_user_id
    )
    if result.status == "pending":
        raise HTTPException(status_code=status.HTTP_202_ACCEPTED, detail="Embedding job enqueued, analysis pending")
    return result
