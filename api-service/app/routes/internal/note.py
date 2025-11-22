from fastapi import APIRouter, Depends, Header, HTTPException, status
from uuid import UUID
from app.schemas.api import NoteCreateRequest, NoteResponse
from app.services.note_service import NoteService
from app.utils.auth import verify_service_token
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/internal/notes", tags=["notes"])

async def get_note_service() -> NoteService:
    return NoteService()

@router.post("", response_model=NoteResponse, status_code=status.HTTP_200_OK)
async def create_note(
    request: NoteCreateRequest,
    x_service_auth: str = Header(..., alias="X-Service-Auth"),
    x_user_id: UUID = Header(..., alias="X-User-Id"),
    service: NoteService = Depends(get_note_service),
):
    logger.info(f"Received create_note request by user_id={x_user_id}")
    verify_service_token(x_service_auth)

    result = await service.create_note(
        user_id=x_user_id,
        request=request
    )
    logger.info(f"Note created successfully note_id={result.note_id} user_id={x_user_id}")
    return result