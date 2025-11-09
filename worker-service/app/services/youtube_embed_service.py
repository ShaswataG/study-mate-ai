# worker-service/app/services/youtube_embed_service.py

import logging
from uuid import UUID

from app.services.base_content_embed_service import BaseContentEmbedService
from app.adapters.embedding_adapter import EmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.content_item_repository import ContentItemRepository

logger = logging.getLogger(__name__)

class YouTubeEmbedService(BaseContentEmbedService):
    async def embed(self, content_item_id: UUID):
        ci_repo = ContentItemRepository(self.session)
        content_item = await ci_repo.get_by_id(content_item_id)
        if content_item is None:
            logger.error(f"Content item {content_item_id} not found")
            return

        youtube_id = content_item.youtube_video_id
        # 1. Fetch transcript using YouTube API (not shown)
        # transcript = fetch_youtube_transcript(youtube_id)
        # 2. Chunk transcript
        # chunks = split_text(transcript)

        # TODO: Get API key and model from config
        from app.adapters.embedding_adapter import OpenAIEmbeddingProvider
        embedding_provider = OpenAIEmbeddingProvider(api_key="", model="text-embedding-ada-002")
        # vectors = await embedding_provider.embed_texts(chunks)

        chunk_repo = ChunkRepository(self.session)
        # persist chunks with embeddings

        logger.info(f"YouTube embedding completed for content_item_id {content_item_id}")
