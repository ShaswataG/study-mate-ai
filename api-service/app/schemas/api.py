from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict
from uuid import UUID
from pydantic import BaseModel, HttpUrl

class ProcessFileRequest(BaseModel):
    content_item_id: str

class ContentItemCreateRequest(BaseModel):
    type: str  # "document" | "video" | "youtube"
    # file or youtube_url will come from form fields

class ContentItemResponse(BaseModel):
    content_item_id: UUID
    file_url: Optional[HttpUrl]
    youtube_url: Optional[HttpUrl]
    type: str
    status: str

class ChatRequest(BaseModel):
    content_item_id: str
    query: str
    top_k: Optional[int] = 5

class NoteCreateRequest(BaseModel):
    content_item_id: UUID
    title: str = Field(..., min_length=1, max_length=255)
    text: str = Field(..., min_length=1)

    class Config:
        schema_extra = {
            "example": {
                "content_item_id": "f47ac10b-58cc-4372a5670e02b2c3d479",
                "title": "Chapter 1 Notes",
                "text": "<p>This is my rich text note content…</p>"
            }
        }

class NoteResponse(BaseModel):
    note_id: UUID
    content_item_id: UUID
    title: str
    text: str
    created_at: str
    updated_at: Optional[str]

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
    response: str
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
    note_text: str = ""
    top_k: Optional[int] = 5
    options: Optional[Dict[str, Any]] = None

class NoteAnalysisResponse(BaseModel):
    analysis_id: Optional[UUID] = None
    note_id: UUID
    score: Optional[float] = None
    summary: Optional[str] = None
    weak_topics: List[Dict[str, str]] = []
    suggestions: List[Dict[str, str]] = []
    model_meta: Dict[str, Any] = {}
    created_at: Optional[str] = None
    status: str