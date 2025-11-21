# api-service/app/services/chat_service.py

from typing import List, Optional
import uuid
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.embedding_adapter import EmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter
from app.adapters.llm_adapter import LLMProvider
from app.repositories.chat_repository import ChatRepository
from app.models.chat_model import Chat  # if you need model class
from app.schemas.api import ChatResponse, SourceItem  # adjust based on your schemas

class ChatService:
    def __init__(
        self,
        db_session: AsyncSession,
        embedding_provider: EmbeddingProvider,
        vectorstore_adapter: VectorStoreAdapter,
        llm_provider: LLMProvider,
        chat_repository: ChatRepository,
    ):
        self.db_session = db_session
        self.embedding_provider = embedding_provider
        self.vectorstore_adapter = vectorstore_adapter
        self.llm_provider = llm_provider
        self.chat_repository = chat_repository

    async def handle_chat(
        self,
        user_id: uuid.UUID,
        content_item_id: uuid.UUID,
        query: str,
        top_k: int = 5
    ) -> ChatResponse:
        """
        Process a chat request:
         - embed the query
         - retrieve top-k chunks from vector store
         - build prompt with retrieved chunks + query
         - call LLM to generate answer
         - persist chat row in DB
         - return answer and sources
        """
        # 1. embed the query
        try:
            query_embedding = await self.embedding_provider.embed_query(query)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to embed query for user {user_id}: {e}")
            raise

        # 2. retrieve relevant chunks
        try:
            chunks = await self.vectorstore_adapter.search(
                content_item_id=content_item_id,
                query_embedding=query_embedding,
                k=top_k
            )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to search vector store for content_item {content_item_id}: {e}")
            raise

        # e.g., chunks is List[ dict{id, text, metadata} ]
        # 3. build prompt (this logic may be internal to LLMAdapter or here)
        # Example prompt: incorporate retrieved chunks
        chunk_texts = [c["text"] for c in chunks]
        prompt = self._build_prompt(query, chunk_texts)

        # 4. call LLM
        try:
            llm_result = await self.llm_provider.generate(prompt=prompt)
            answer = llm_result.answer
            model_meta = llm_result.meta  # tokens used, cost, model name etc
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"LLM generation failed for user {user_id}: {e}")
            raise

        # 5. persist chat
        # sources can include chunk ids or metadata
        sources_dict = [
            {"id": c.get("id"), "content_item_id": content_item_id, "content": c["text"], "metadata": c.get("metadata", {})} for c in chunks
        ]
        try:
            chat = await self.chat_repository.create_chat(
                user_id=user_id,
                content_item_id=content_item_id,
                query=query,
                response=answer,
                sources=sources_dict,
                model_meta=model_meta,
            )
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Failed to persist chat for user {user_id}: {e}")
            raise

        # 6. prepare response
        response_model = ChatResponse(
            chat_id=str(chat.id),
            response=answer,
            sources=sources_dict,
            model_meta=model_meta
        )
        return response_model

    def _build_prompt(self, query: str, chunk_texts: List[str]) -> str:
        """
        Internal helper to build the LLM prompt from the query and retrieved chunk texts.
        You might refine this (template config, truncation, etc).
        """
        # Simple example:
        context = "\n\n".join(chunk_texts)
        prompt = f"You are an educational assistant. The user asked:\n\"{query}\"\n" \
                 f"Use the following context from the content:\n{context}\n" \
                 "Provide a clear, concise answer."
        return prompt

    # Additional helper methods if needed, e.g., retrieving chat history:
    async def list_chats_for_content_item(
        self,
        user_id: uuid.UUID,
        content_item_id: uuid.UUID
    ) -> List[Chat]:
        return await self.chat_repository.get_chats_by_content_item(user_id, content_item_id)

    async def get_recent_chats(
        self,
        user_id: uuid.UUID,
        limit: int = 10
    ) -> List[Chat]:
        return await self.chat_repository.get_recent_chats(user_id, limit)

    async def delete_chats_for_content_item(
        self,
        user_id: uuid.UUID,
        content_item_id: uuid.UUID
    ) -> int:
        return await self.chat_repository.delete_chats_by_content_item(user_id, content_item_id)