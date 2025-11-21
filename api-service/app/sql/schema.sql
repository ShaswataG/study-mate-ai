-- ===================================================
-- StudyMate AI — Database Schema (Postgres + pgvector)
-- ===================================================

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS vector;

-- ===================================================
-- users
-- ===================================================
CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  clerk_user_id TEXT UNIQUE NOT NULL,
  email TEXT,
  name TEXT,
  created_at timestamptz DEFAULT now()
);

-- ===================================================
-- content_items
-- ===================================================
CREATE TABLE IF NOT EXISTS content_items (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  owner_id UUID REFERENCES users(id) ON DELETE SET NULL,
  title TEXT,
  file_url TEXT NOT NULL,
  file_size BIGINT,
  type TEXT NOT NULL DEFAULT 'document',  -- e.g., 'document', 'youtube', 'video', etc.
  mime TEXT,
  duration_seconds INT,
  thumbnail_url TEXT,
  youtube_video_id TEXT,
  transcript_uri TEXT NULL,
  status TEXT NOT NULL DEFAULT 'uploaded',  -- uploaded|queued|processing|ready|error
  meta JSONB DEFAULT '{}'::jsonb,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_content_items_owner_id ON content_items(owner_id);
CREATE INDEX IF NOT EXISTS idx_content_items_status ON content_items(status);
CREATE INDEX IF NOT EXISTS idx_content_items_type ON content_items(type);

-- ===================================================
-- chunks (vector store)
-- ===================================================
CREATE TABLE IF NOT EXISTS chunks (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  content_item_id UUID REFERENCES content_items(id) ON DELETE CASCADE,
  chunk_index INT,
  text TEXT,
  metadata JSONB DEFAULT '{}'::jsonb,
  embedding vector(1536),
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_chunks_embedding ON chunks USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
CREATE INDEX IF NOT EXISTS idx_chunks_content_item_id ON chunks(content_item_id);

-- ===================================================
-- jobs
-- ===================================================
CREATE TABLE IF NOT EXISTS jobs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  job_type TEXT NOT NULL,
  payload JSONB,
  status TEXT NOT NULL DEFAULT 'queued',  -- queued|processing|completed|failed
  attempts INT DEFAULT 0,
  progress NUMERIC DEFAULT 0,
  error TEXT,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);
CREATE INDEX IF NOT EXISTS idx_jobs_job_type ON jobs(job_type);

-- ===================================================
-- chats
-- ===================================================
CREATE TABLE IF NOT EXISTS chats (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE SET NULL,
  content_item_id UUID REFERENCES content_items(id) ON DELETE SET NULL,
  query TEXT,
  response TEXT,
  sources JSONB DEFAULT '[]'::jsonb,
  model_meta JSONB DEFAULT '{}'::jsonb,
  created_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_chats_user_id ON chats(user_id);
CREATE INDEX IF NOT EXISTS idx_chats_content_item_id ON chats(content_item_id);

-- ===================================================
-- notes
-- ===================================================
CREATE TABLE IF NOT EXISTS notes (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE SET NULL,
  content_item_id UUID REFERENCES content_items(id) ON DELETE SET NULL,
  title TEXT,
  text TEXT,
  meta JSONB DEFAULT '{}'::jsonb,
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_notes_user_id ON notes(user_id);
CREATE INDEX IF NOT EXISTS idx_notes_content_item_id ON notes(content_item_id);

-- ===================================================
-- note_analysis (analysis results)
-- ===================================================
CREATE TABLE IF NOT EXISTS note_analysis (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  note_id UUID REFERENCES notes(id) ON DELETE CASCADE,
  user_id UUID REFERENCES users(id) ON DELETE SET NULL,
  content_item_id UUID REFERENCES content_items(id) ON DELETE SET NULL,
  score NUMERIC,
  summary TEXT,
  weak_topics JSONB DEFAULT '[]'::jsonb,
  suggestions JSONB DEFAULT '[]'::jsonb,
  model_meta JSONB DEFAULT '{}'::jsonb,
  created_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_note_analysis_note_id ON note_analysis(note_id);
CREATE INDEX IF NOT EXISTS idx_note_analysis_user_id ON note_analysis(user_id);

-- ===================================================
-- mcq_questions
-- ===================================================
CREATE TABLE IF NOT EXISTS mcq_questions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  content_item_id UUID REFERENCES content_items(id) ON DELETE SET NULL,
  question TEXT NOT NULL,
  options JSONB NOT NULL,
  correct_option INT NOT NULL,
  metadata JSONB DEFAULT '{}'::jsonb,
  created_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_mcq_questions_content_item_id ON mcq_questions(content_item_id);

-- ===================================================
-- mcq_responses
-- ===================================================
CREATE TABLE IF NOT EXISTS mcq_responses (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID REFERENCES users(id) ON DELETE SET NULL,
  question_id UUID REFERENCES mcq_questions(id) ON DELETE CASCADE,
  selected_option INT,
  correct BOOLEAN,
  created_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_mcq_responses_user_id ON mcq_responses(user_id);
CREATE INDEX IF NOT EXISTS idx_mcq_responses_question_id ON mcq_responses(question_id);

-- ===================================================
-- note_embeddings (for hybrid embedding approach)
-- ===================================================
CREATE TABLE IF NOT EXISTS note_embeddings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  note_id UUID NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
  embedding vector(1536),
  status TEXT NOT NULL DEFAULT 'pending',  -- pending|ready|error
  updated_at timestamptz NOT NULL DEFAULT now(),
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_note_embeddings_note_id ON note_embeddings(note_id);

-- ===================================================
-- note_context (optional: pre-searched relevant chunks for each note)
-- ===================================================
CREATE TABLE IF NOT EXISTS note_context (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  note_id UUID NOT NULL REFERENCES notes(id) ON DELETE CASCADE,
  chunk_id UUID NOT NULL REFERENCES chunks(id) ON DELETE CASCADE,
  metadata JSONB DEFAULT '{}'::jsonb,
  created_at timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_note_context_note_id ON note_context(note_id);
CREATE INDEX IF NOT EXISTS idx_note_context_chunk_id ON note_context(chunk_id);

-- ===================================================
-- embeddings_cache (optional caching table)
-- ===================================================
CREATE TABLE IF NOT EXISTS embeddings_cache (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source_type TEXT,
  source_id UUID,
  text_hash TEXT,
  vector vector(1536),
  created_at timestamptz DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_embeddings_cache_text_hash ON embeddings_cache(text_hash);

-- ===================================================
-- audit_logs (optional)
-- ===================================================
CREATE TABLE IF NOT EXISTS audit_logs (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source TEXT,
  action TEXT,
  payload JSONB,
  created_at timestamptz DEFAULT now()
);

