from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    POSTGRES_URL: str
    RABBITMQ_URL: str
    JOB_QUEUE_NAME: str = "jobs"
    # other settings
    class Config:
        env_file = ".env"

settings = Settings()
