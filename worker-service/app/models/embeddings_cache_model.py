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

class EmbeddingsCache(Base):
    __tablename__ = "embeddings_cache"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_type = Column(String, nullable=True)
    source_id = Column(UUID(as_uuid=True), nullable=True)
    text_hash = Column(String, nullable=True)
    vector = Column(Vector(1536), nullable=True)  # adjust dimension
    created_at = Column(DateTime(timezone=True), server_default=func.now())