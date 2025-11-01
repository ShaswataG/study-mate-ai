# app/worker.py
import asyncio
from app.adapters.job_queue_adapter import JobQueueAdapter
from app.services.ingestion_service import process_document_job
# from app.services.video_ingestion_service import process_video_job

async def main():
    adapter = JobQueueAdapter()
    handlers = {
        "PROCESS_DOCUMENT": process_document_job,
        # "PROCESS_VIDEO": process_video_job
    }
    await adapter.consume(handlers)

if __name__ == "__main__":
    asyncio.run(main())
