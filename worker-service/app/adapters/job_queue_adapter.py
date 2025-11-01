# app/adapters/job_queue_adapter.py
import asyncio
import aio_pika
from typing import Callable, Dict

from app.config import settings

class JobQueueAdapter:
    def __init__(self):
        self.url = settings.RABBITMQ_URL
        self.queue_name = settings.JOB_QUEUE_NAME

    async def enqueue(self, job_type: str, payload: dict) -> None:
        connection = await aio_pika.connect_robust(self.url)
        channel = await connection.channel()
        queue = await channel.declare_queue(self.queue_name, durable=True)
        message_body = {"job_type": job_type, "payload": payload}
        await channel.default_exchange.publish(
            aio_pika.Message(body=str(message_body).encode()),
            routing_key=queue.name,
        )
        await connection.close()

    async def consume(self, handlers: Dict[str, Callable[[dict], None]]):
        connection = await aio_pika.connect_robust(self.url)
        channel = await connection.channel()
        queue = await channel.declare_queue(self.queue_name, durable=True)

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    body = message.body.decode()
                    # parse body (job_type, payload)
                    job_type = ...
                    payload = ...
                    handler = handlers.get(job_type)
                    if handler:
                        await handler(payload)
                    else:
                        # unknown job type
                        pass

        await connection.close()
