# app/config.py
from pydantic import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    FASTAPI_SERVICE_KEY: str
    CLERK_JWKS_URL: str | None = None  # optional: endpoint to verify Clerk tokens
    EMBEDDING_DIM: int = 1536
    
    # Job queue settings
    RABBITMQ_URL: str = "amqp://guest:guest@localhost:5672/"
    JOB_QUEUE_NAME: str = "jobs"

    # optional object storage config
    STORAGE_BASE_URL: str | None = None
    # Add other provider keys (embedding, llm) here as env vars.

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
