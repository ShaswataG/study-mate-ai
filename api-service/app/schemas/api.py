from pydantic import BaseModel
from typing import List, Optional, Any, Dict
from uuid import UUID

class ProcessFileRequest(BaseModel):
    content_item_id: str

class ChatRequest(BaseModel):
    content_item_id: str
    query: str
    top_k: Optional[int] = 5

class AnalyzeNoteRequest(BaseModel):
    note_id: Optional[str] = None
    content_item_id: Optional[str] = None
    note_text: Optional[str] = None

class GenerateMCQRequest(BaseModel):
    content_item_id: str
    count: int = 5
    difficulty: Optional[str] = "medium"

class ChatResponse(BaseModel):
    chat_id: str
    respose: str
    sources: List[dict]
    model_meta: Optional[dict] = None

class ChatItem(BaseModel):
    chat_id: UUID
    query: str
    response: str
    sources: List[SourceItem]
    model_meta: dict
    created_at: str

class ChatListResponse(BaseModel):
    chats: List[ChatItem]

class DeleteChatsResponse(BaseModel):
    deleted: int

class SourceItem(BaseModel):
    id: Optional[UUID]
    content_item_id: Optional[UUID]
    content: str
    score: Optional[float] = None
    metadata: Optional[dict] = None

class NoteAnalysisRequest(BaseModel):
    note_id: UUID
    content_item_id: Optional[UUID] = None
    score: float
    summary: Optional[str] = None
    weak_topics: Optional[List[Dict[str, str]]] = None
    suggestions: Optional[List[Dict[str, str]]] = None
    model_meta: Optional[Dict[str, any]] = None

class NoteAnalysisResponse(BaseModel):
    analysis_id: UUID
    note_id: UUID
    score: float
    summary: Optional[str]
    weak_topics: List[Dict[str, str]]
    suggestions: List[Dict[str, str]]
    model_meta: Dict[str, any]
    created_at: str
    status: str