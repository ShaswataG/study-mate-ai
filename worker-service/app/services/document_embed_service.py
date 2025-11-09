# worker-service/app/services/document_embed_service.py

import logging
from uuid import UUID

from app.services.base_content_embed_service import BaseContentEmbedService
from app.adapters.embedding_adapter import EmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter
from app.repositories.chunk_repository import ChunkRepository
from app.repositories.content_item_repository import ContentItemRepository
# from app.repositories.jobs_repository import JobsRepository  # optional for status update

logger = logging.getLogger(__name__)

class DocumentEmbedService(BaseContentEmbedService):
    async def embed(self, content_item_id: UUID):
        # 1. Load content item metadata
        ci_repo = ContentItemRepository(self.session)
        content_item = await ci_repo.get_by_id(content_item_id)
        if content_item is None:
            logger.error(f"Content item {content_item_id} not found")
            return

        file_url = content_item.file_url
        # 2. Download/parse PDF/book text (not shown)
        # text_chunks = parse_pdf(file_url)

        # 3. Embed chunks
        # TODO: Get API key and model from config
        from app.adapters.embedding_adapter import OpenAIEmbeddingProvider
        embedding_provider = OpenAIEmbeddingProvider(api_key="", model="text-embedding-ada-002")
        # Suppose text_chunks is List[str]
        # vectors = await embedding_provider.embed_texts(text_chunks)

        # 4. Persist chunks with embeddings
        chunk_repo = ChunkRepository(self.session)
        # for each idx, chunk_text, vector: chunk_repo.upsert(...)
        # Not shown: loop and persist

        logger.info(f"Document embedding completed for content_item_id {content_item_id}")
