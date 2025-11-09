# worker-service/app/job_handlers/embed_content_item_job.py

import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_db_session
from app.services.embed_service_factory import EmbedServiceFactory

logger = logging.getLogger(__name__)

async def handle_embed_content_item_job(payload: dict):
    """
    Job handler for job_type = "EMBED_CONTENT_ITEM".
    Payload example:
      {
        "content_item_id": "<uuid>",
        "user_id": "<uuid>",
        "type": "document"  # or "video", "youtube"
      }
    """
    try:
        content_item_id = UUID(payload["content_item_id"])
        content_type = payload["type"]
        # user_id = UUID(payload["user_id"])  # optionally for logging
    except Exception as e:
        logger.error(f"Invalid payload for EMBED_CONTENT_ITEM: {payload} – error: {e}")
        return

    async with get_db_session() as session:
        service = EmbedServiceFactory.get_service(content_type, session)
        await service.embed(content_item_id=content_item_id)
    logger.info(f"EMBED_CONTENT_ITEM job completed for content_item_id {content_item_id}")
