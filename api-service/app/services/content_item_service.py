import uuid
import logging
from typing import Optional
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db_session
from app.repositories.content_item_repository import ContentItemRepository
from app.adapters.storage_adapter import StorageAdapter  # abstract storage interface
from app.adapters.job_queue_adapter import JobQueueAdapter
from app.schemas.api import ContentItemResponse

logger = logging.getLogger(__name__)

class ContentItemService:
    def __init__(self):
        self.storage = StorageAdapter()  # default implementation using Cloudinary
        self.job_queue = JobQueueAdapter()

    async def upload_and_enqueue(
        self,
        user_id: uuid.UUID,
        type: str,
        file: Optional[UploadFile] = None,
        youtube_url: Optional[str] = None,
    ) -> ContentItemResponse:
        # 1. Upload file (if provided)
        file_url = None
        if file:
            try:
                # StorageAdapter handles upload; returns URL
                file_url = await self.storage.upload_file(file)
                logger.info(f"File uploaded successfully for user {user_id}, type: {type}")
            except Exception as e:
                logger.error(f"File upload failed for user {user_id}: {e}")
                raise

        # 2. Store metadata in DB
        try:
            async with get_db_session() as session:
                repo = ContentItemRepository(session)
                content_item = await repo.create_content_item(
                    owner_id=user_id,
                    type=type,
                    file_url=file_url,
                    youtube_url=youtube_url,
                    status="uploaded"
                )
                logger.info(f"Content item created: {content_item.id} for user {user_id}")
        except Exception as e:
            logger.error(f"Failed to create content item for user {user_id}: {e}")
            raise

        # 3. Enqueue processing job
        try:
            await self.job_queue.enqueue(
                job_type="PROCESS_CONTENT_ITEM",
                payload={
                    "content_item_id": str(content_item.id),
                    "user_id": str(user_id),
                    "type": type
                }
            )
            logger.info(f"Processing job enqueued for content_item_id: {content_item.id}")
        except Exception as e:
            logger.error(f"Failed to enqueue job for content_item {content_item.id}: {e}")
            raise

        return ContentItemResponse(
            content_item_id=content_item.id,
            file_url=content_item.file_url,
            youtube_url=content_item.youtube_url,
            type=content_item.type,
            status=content_item.status
        )