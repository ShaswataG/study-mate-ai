# api-service/app/routes/internal/chat.py

from fastapi import APIRouter, Depends, Header, HTTPException, status
from uuid import UUID

from app.schemas.api import ChatRequest, ChatResponse, ChatListResponse, DeleteChatsResponse
from app.services.chat_service import ChatService
from app.db import get_db_session
from app.adapters.embedding_adapter import EmbeddingProvider, OpenAIEmbeddingProvider
from app.adapters.vectorstore_adapter import VectorStoreAdapter, PostgresPgVectorAdapter
from app.adapters.llm_adapter import LLMProvider, OpenAILLMProvider
from app.repositories.chat_repository import ChatRepository
from app.utils.auth import verify_service_token

router = APIRouter(prefix="", tags=["chat"])

async def get_chat_service(db_session=Depends(get_db_session)) -> ChatService:
    # TODO: Get API keys and models from config
    embedding_provider = OpenAIEmbeddingProvider(api_key="", model="text-embedding-ada-002")
    vectorstore_adapter = PostgresPgVectorAdapter(db_session=db_session)
    llm_provider = OpenAILLMProvider(api_key="", model="gpt-4")
    chat_repo = ChatRepository(db_session)
    service = ChatService(
        db_session=db_session,
        embedding_provider=embedding_provider,
        vectorstore_adapter=vectorstore_adapter,
        llm_provider=llm_provider,
        chat_repository=chat_repo,
    )
    return service

@router.post("", response_model=ChatResponse)
async def post_chat(
    request: ChatRequest,
    x_service_auth: str = Header(..., alias="X-Service-Auth"),
    x_user_id: UUID = Header(..., alias="X-User-Id"),
    chat_service: ChatService = Depends(get_chat_service),
):
    # 1. verify that the calling service is authorized
    verify_service_token(x_service_auth)

    # 2. Convert content_item_id from string to UUID
    try:
        content_item_uuid = UUID(request.content_item_id)
    except (ValueError, AttributeError) as e:
        raise HTTPException(status_code=400, detail=f"Invalid content_item_id: {e}")
    
    # 3. Delegate to service
    result = await chat_service.handle_chat(
        user_id=x_user_id,
        content_item_id=content_item_uuid,
        query=request.query,
        top_k=request.top_k or 5
    )
    return result

@router.get("/list/{content_item_id}", response_model=ChatListResponse)
async def list_chats(
    content_item_id: UUID,
    x_service_auth: str = Header(..., alias="X-Service-Auth"),
    x_user_id: UUID = Header(..., alias="X-User-Id"),
    chat_service: ChatService = Depends(get_chat_service),
):
    verify_service_token(x_service_auth)

    chat_rows = await chat_service.list_chats_for_content_item(
        user_id=x_user_id,
        content_item_id=content_item_id
    )
    return ChatListResponse(chats=chat_rows)

@router.delete("/delete/{content_item_id}", response_model=DeleteChatsResponse)
async def delete_chats(
    content_item_id: UUID,
    x_service_auth: str = Header(..., alias="X-Service-Auth"),
    x_user_id: UUID = Header(..., alias="X-User-Id"),
    chat_service: ChatService = Depends(get_chat_service),
):
    verify_service_token(x_service_auth)

    deleted_count = await chat_service.delete_chats_for_content_item(
        user_id=x_user_id,
        content_item_id=content_item_id
    )
    return DeleteChatsResponse(deleted=deleted_count)
