# worker-service/app/worker.py

import asyncio
import logging
from app.adapters.job_queue_adapter import JobQueueAdapter
from app.job_handlers.embed_note_job import handle_embed_note_job
from app.job_handlers.process_content_item_job import handle_process_content_item_job
# import other handlers...

logger = logging.getLogger(__name__)

async def main():
    try:
        adapter = JobQueueAdapter()
        handlers = {
            "EMBED_NOTE": handle_embed_note_job,
            "PROCESS_CONTENT_ITEM": handle_process_content_item_job,
            # other job types…
        }
        logger.info("Worker starting, consuming jobs...")
        await adapter.consume(handlers)
    except Exception as e:
        logger.error(f"Worker failed to start: {e}")
        raise
if __name__ == "__main__":
    asyncio.run(main())