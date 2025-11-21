from fastapi import APIRouter, Depends, Header, UploadFile, File, Form, HTTPException, status
from uuid import UUID
from typing import Optional
import logging

from app.services.content_item_service import ContentItemService
from app.schemas.api import ContentItemCreateRequest, ContentItemResponse
from app.utils.auth import verify_service_token

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/internal/content-items", tags=["content-items"])

async def get_content_item_service() -> ContentItemService:
    return ContentItemService()

@router.post("", response_model=ContentItemResponse, status_code=status.HTTP_200_OK)
async def create_content_item(
    file: Optional[UploadFile] = File(None),
    youtube_url: Optional[str] = Form(None),
    type: str = Form(...),  # "document" | "video" | "youtube"
    x_service_auth: str = Header(..., alias="X-Service-Auth"),
    x_user_id: UUID = Header(..., alias="X-User-Id"),
    service: ContentItemService = Depends(get_content_item_service),
):
    verify_service_token(x_service_auth)

    if type in ("document", "video") and file is None:
        logger.warning(f"File not provided for type {type} by user {x_user_id}")
        raise HTTPException(status_code=400, detail="File must be provided for document/video type")
    if type == "youtube" and not youtube_url:
        logger.warning(f"YouTube URL not provided by user {x_user_id}")
        raise HTTPException(status_code=400, detail="youtube_url must be provided for youtube type")

    try:
        result = await service.upload_and_enqueue(
            user_id=x_user_id,
            type=type,
            file=file,
            youtube_url=youtube_url
        )
        logger.info(f"Content item created successfully for user {x_user_id}, type: {type}")
        return result
    except Exception as e:
        logger.error(f"Failed to create content item for user {x_user_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to create content item")