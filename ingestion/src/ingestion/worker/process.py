import typer
from pathlib import Path
import asyncio

from ingestion.config import load_blob_settings
from ingestion.blobstore.factory import create_blobstore
from ingestion.parsers.pipeline import (
    process_and_store,
    load_document_from_blobstore,
)
from ingestion.chunking import chunk_document

def process_document(document_key: str, blobstore):
    
    try:
        typer.echo("initiating document processing...")
       

        # Load document from blobstore
        document = load_document_from_blobstore(key=document_key, blobstore=blobstore)
        typer.echo(
                    f"Extracted document: {document.name} "
                    f"(version: {document.version})"
                )
        typer.echo("Generating chunks...")

        # Generate chunks from the document
        result = chunk_document(
            document=document,
            # source_path=file_path
        )

        print("Chunking completed successfully.")

        print(f"Document: {result.document.filename}")
        print(f"Pages: {result.document.page_count}")
        print(f"Generated chunks: {len(result.chunks)}")

        
    except Exception as e:
        typer.echo(f"Error occurred: {e}", err=True)
        raise typer.Exit(code=1)

    return result