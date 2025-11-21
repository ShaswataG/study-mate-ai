from sqlalchemy import (
    Column,
    String,
    Text,
    Integer,
    BigInteger,
    Boolean,
    DateTime,
    JSON,
    ForeignKey,
    func,
    Numeric,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from pgvector.sqlalchemy import Vector  # from pgvector-python integration

import uuid

Base = declarative_base()

class ContentItem(Base):
    __tablename__ = "content_items"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    title = Column(Text, nullable=True)
    type = Column(String, nullable=False, default="document")  # 'document', 'video', 'youtube', etc.
    status = Column(String, nullable=False, default="uploaded")
    meta = Column(JSON, nullable=False, server_default="{}")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    # fields for documents & videos
    file_url = Column(Text, nullable=False)
    file_size = Column(BigInteger, nullable=True)
    mime = Column(String, nullable=True)

    # fields for video / YouTube
    duration_seconds = Column(Integer, nullable=True)
    thumbnail_url = Column(Text, nullable=True)
    youtube_video_id = Column(Text, nullable=True)
    transcript_uri = Column(Text, nullable=True)

    