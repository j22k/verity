
import json
import aio_pika


async def publish_document(document_key: str):
    """
    Publish a document key to RabbitMQ.
    """

    connection = await aio_pika.connect_robust(
        "amqp://guest:guest@localhost/"
    )

    async with connection:

        channel = await connection.channel()

        # 1. Declare exchange
        exchange = await channel.declare_exchange(
            "document_exchange",
            aio_pika.ExchangeType.DIRECT,
            durable=True
        )

        # 2. Declare queue
        queue = await channel.declare_queue(
            "document_ingestion",
            durable=True
        )

        # 3. Bind queue to exchange
        await queue.bind(
            exchange,
            routing_key="document.uploaded"
        )

        # 4. Construct message
        payload = {
            "document_key": document_key
        }

        message = aio_pika.Message(
            body=json.dumps(payload).encode("utf-8"),
            content_type="application/json",
            delivery_mode=aio_pika.DeliveryMode.PERSISTENT
        )

        # 5. Publish message
        await exchange.publish(
            message,
            routing_key="document.uploaded"
        )

        print(f"Published document: {document_key}")
