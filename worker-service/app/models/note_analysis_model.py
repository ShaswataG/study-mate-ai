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

class NoteAnalysis(Base):
    __tablename__ = "note_analysis"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    note_id = Column(UUID(as_uuid=True), ForeignKey("notes.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    content_item_id = Column(UUID(as_uuid=True), ForeignKey("content_items.id"), nullable=True)
    score = Column(Numeric, nullable=True)
    summary = Column(Text, nullable=True)
    weak_topics = Column(JSON, nullable=False, server_default="[]")
    suggestions = Column(JSON, nullable=False, server_default="[]")
    model_meta = Column(JSON, nullable=False, server_default="{}")
    created_at = Column(DateTime(timezone=True), server_default=func.now())