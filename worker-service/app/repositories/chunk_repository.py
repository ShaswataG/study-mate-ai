from typing import List, Optional, Dict, Any
from uuid import UUID
from ..db import run_db
from pgvector import Vector  # from pgvector package

# A small dataclass for chunk records (could use pydantic)
def _upsert_chunks(conn, cur, chunks: List[Dict[str, Any]]):
    """
    chunks: list of dicts with keys:
      - id (uuid string)
      - content_item_id (uuid)
      - chunk_index (int)
      - text (str)
      - embedding (list[float])
      - metadata (json serializable)
    """
    sql = """
    INSERT INTO chunks (id, content_item_id, chunk_index, text, metadata, embedding, created_at, updated_at)
    VALUES (%s, %s, %s, %s, %s, %s, now(), now())
    ON CONFLICT (id) DO UPDATE
      SET text = EXCLUDED.text,
          metadata = EXCLUDED.metadata,
          embedding = EXCLUDED.embedding,
          updated_at = now();
    """
    for ch in chunks:
        cur.execute(sql, (
            ch["id"],
            ch["content_item_id"],
            ch.get("chunk_index"),
            ch["text"],
            psycopg2.extras.Json(ch.get("metadata", {})),
            Vector(ch["embedding"]),
        ))


async def upsert_chunks(chunks: List[Dict[str, Any]]):
    import psycopg2.extras  # local import so module import doesn't fail if not present
    return await run_db(_upsert_chunks, chunks)


def _search_by_vector(conn, cur, vector, top_k: int = 5):
    """
    Returns rows: id, content_item_id, text, metadata, distance
    Uses pgvector '<->' operator (distance).
    """
    sql = """
    SELECT id, content_item_id, text, metadata, embedding <-> %s AS distance
    FROM chunks
    ORDER BY embedding <-> %s
    LIMIT %s;
    """
    cur.execute(sql, (Vector(vector), Vector(vector), top_k))
    return cur.fetchall()


async def search_by_vector(vector: List[float], top_k: int = 5):
    rows = await run_db(_search_by_vector, vector, top_k)
    # map rows to dict
    result = []
    for r in rows:
        result.append({
            "id": r[0],
            "content_item_id": r[1],
            "text": r[2],
            "metadata": r[3],
            "distance": r[4],
        })
    return result
