# worker-service/app/services/document_processing_service.py

import logging
from uuid import UUID
from app.adapters.embedding_adapter import EmbeddingProvider, OpenAIEmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter
from app.repositories.content_item_repository import ContentItemRepository
from app.repositories.chunk_repository import ChunkRepository
from app.services.base_content_processing_service import BaseContentProcessingService

logger = logging.getLogger(__name__)

class DocumentProcessingService(BaseContentProcessingService):
    async def process(self, content_item_id: UUID):
        try:
            repo = ContentItemRepository(self.session)
            ci = await repo.get_by_id(content_item_id)
            if not ci:
                logger.error(f"ContentItem {content_item_id} not found (document).")
                return

            file_url = ci.file_url
            logger.info(f"Processing document for content_item_id {content_item_id}, file_url: {file_url}")
            # 1. Download document (pdf or text) via file_url
            # 2. Parse document into text chunks (not shown)
            # e.g. text_chunks = parse_pdf(file_url)
            # TODO: Get API key and model from config
            embedding_provider = OpenAIEmbeddingProvider(api_key="", model="text-embedding-ada-002")
            # vectors = await embedding_provider.embed_texts(text_chunks)
            # 3. Persist chunks with embeddings
            chunk_repo = ChunkRepository(self.session)
            # for idx, text, vector in zip(...):
            #    await chunk_repo.upsert(...)

            logger.info(f"DocumentProcessingService completed for {content_item_id}")
        except Exception as e:
            logger.error(f"DocumentProcessingService failed for {content_item_id}: {e}")
            raise
