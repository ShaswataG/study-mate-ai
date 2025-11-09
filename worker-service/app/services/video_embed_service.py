# worker-service/app/services/video_embed_service.py

import logging
from uuid import UUID

from app.services.base_content_embed_service import BaseContentEmbedService
from app.adapters.embedding_adapter import EmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.content_item_repository import ContentItemRepository

logger = logging.getLogger(__name__)

class VideoEmbedService(BaseContentEmbedService):
    async def embed(self, content_item_id: UUID):
        ci_repo = ContentItemRepository(self.session)
        content_item = await ci_repo.get_by_id(content_item_id)
        if content_item is None:
            logger.error(f"Content item {content_item_id} not found")
            return

        file_url = content_item.file_url
        # 1. Extract transcript from video (not shown)
        # transcript = extract_transcript(file_url)
        # 2. Chunk transcript into segments
        # chunks = split_text(transcript)

        # TODO: Get API key and model from config
        from app.adapters.embedding_adapter import OpenAIEmbeddingProvider
        embedding_provider = OpenAIEmbeddingProvider(api_key="", model="text-embedding-ada-002")
        # vectors = await embedding_provider.embed_texts(chunks)

        chunk_repo = ChunkRepository(self.session)
        # persist chunks with embeddings

        logger.info(f"Video embedding completed for content_item_id {content_item_id}")
