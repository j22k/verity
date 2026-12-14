
import asyncio
import json
import aio_pika

from ingestion.config import load_blob_settings
from ingestion.blobstore.factory import create_blobstore
from ingestion.worker.process import process_document
async def receive_message():

    connection = await aio_pika.connect_robust(
        "amqp://guest:guest@localhost/"
    )

    async with connection:

        channel = await connection.channel()

        # Limit unacknowledged messages
        await channel.set_qos(prefetch_count=1)

        queue = await channel.declare_queue(
            "document_ingestion",
            durable=True
        )
        # Initialize blobstore
        settings = load_blob_settings()
        blobstore = create_blobstore(settings)

        print("Waiting for document messages...")

        async with queue.iterator() as queue_iter:

            async for message in queue_iter:

                async with message.process():

                    payload = json.loads(
                        message.body.decode("utf-8")
                    )

                    document_key = payload["document_key"]

                    print(
                        f"Received document key: {document_key}"
                    )

                    # Process the document
                    await asyncio.to_thread(process_document, document_key=document_key, blobstore=blobstore)

   
