import logging
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db_session
from app.services.content_processing_service_factory import ContentProcessingServiceFactory
from app.repositories.content_item_repository import ContentItemRepository

logger = logging.getLogger(__name__)

async def handle_process_content_item_job(payload: dict):
    """
    Job handler for job_type = PROCESS_CONTENT_ITEM.
    Payload example:
      { "content_item_id": "<uuid>", "user_id": "<uuid>", "type": "document"|"video"|"youtube" }
    """
    try:
        content_item_id = UUID(payload["content_item_id"])
        content_type = payload["type"]
        # user_id = UUID(payload["user_id"])
    except Exception as e:
        logger.error(f"Invalid payload for PROCESS_CONTENT_ITEM: {payload} – error: {e}")
        return

    try:
        async with get_db_session() as session:
            ci_repo = ContentItemRepository(session)
            # Set status = "processing"
            try:
                await ci_repo.update_status(content_item_id, status="processing")
                logger.info(f"Status updated to 'processing' for content_item_id {content_item_id}")
            except Exception as e:
                logger.error(f"Failed to update status to 'processing' for content_item_id {content_item_id}: {e}")
                raise

            service = ContentProcessingServiceFactory.get_service(content_type, session)
            try:
                await service.process(content_item_id)
            except Exception as e:
                logger.error(f"Processing failed for content_item_id {content_item_id}: {e}")
                # On failure, set status = "error"
                try:
                    await ci_repo.update_status(content_item_id, status="error")
                except Exception as update_error:
                    logger.error(f"Failed to update status to 'error' for content_item_id {content_item_id}: {update_error}")
                raise
            else:
                # On success
                try:
                    await ci_repo.update_status(content_item_id, status="ready")
                    logger.info(f"Status updated to 'ready' for content_item_id {content_item_id}")
                except Exception as e:
                    logger.error(f"Failed to update status to 'ready' for content_item_id {content_item_id}: {e}")
                    raise
    except Exception as e:
        logger.error(f"PROCESS_CONTENT_ITEM job failed for content_item_id {content_item_id}: {e}")
        raise

    logger.info(f"PROCESS_CONTENT_ITEM job completed for content_item_id {content_item_id}")