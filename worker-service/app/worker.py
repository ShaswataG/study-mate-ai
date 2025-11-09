# worker-service/app/worker.py

import asyncio
from app.adapters.job_queue_adapter import JobQueueAdapter
from app.job_handlers.embed_note_job import handle_embed_note_job
from app.job_handlers.embed_content_item_job import handle_embed_content_item_job
# import other handlers...

async def main():
    adapter = JobQueueAdapter()
    handlers = {
        "EMBED_NOTE": handle_embed_note_job,
        "EMBED_CONTENT_ITEM": handle_embed_content_item_job,
        # other job types…
    }
    await adapter.consume(handlers)
if __name__ == "__main__":
    asyncio.run(main())