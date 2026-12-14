
import typer
import asyncio

from pathlib import Path

from ingestion.config import load_blob_settings
from ingestion.blobstore.factory import create_blobstore
from ingestion.parsers.pipeline import process_and_store
from ingestion.producer.publisher import publish_document


def upload(
    file_path: Path = typer.Argument(
        ...,
        exists=True,
        file_okay=True,
        dir_okay=False,
        readable=True
    )
):
    """
    Upload original document and publish its key to RabbitMQ.
    """

    try:
        # 1. Initialize blobstore
        settings = load_blob_settings()
        blobstore = create_blobstore(settings)

        typer.echo(f"Uploading file: {file_path}")

        # 2. Store original document
        typer.echo("Storing document...")

        document_key = process_and_store(
            file_path=file_path,
            blobstore=blobstore
        )

        typer.echo(f"Document stored: {document_key}")

        # 3. Publish document key to RabbitMQ
        typer.echo("Publishing message to RabbitMQ...")

        asyncio.run(
            publish_document(document_key)
        )

        typer.echo("Message published successfully!")
        typer.echo("Ingestion job submitted.")

    except Exception as e:
        typer.echo(f"Error occurred: {e}", err=True)
        raise typer.Exit(code=1)
