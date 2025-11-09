# app/services/ingestion_service.py
# from app.repositories.document_repository import DocumentRepository
from app.adapters.embedding_adapter import EmbeddingProvider
# from app.adapters.vectorstore_adapter import VectorStoreAdapter

async def process_document_job(payload: dict):
    content_item_id = payload["content_item_id"]
    # await DocumentRepository.update_status(content_item_id, "processing")
    # extract text chunks – implement your logic
    texts = ["chunk1", "chunk2"]
    embedder = EmbeddingProvider()
    embeddings = await embedder.embed_texts(texts)
    # vs = VectorStoreAdapter()
    # await vs.upsert_chunks(content_item_id, texts, embeddings)
    # await DocumentRepository.update_status(content_item_id, "ready")
