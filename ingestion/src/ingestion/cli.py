import typer 
import asyncio
app= typer.Typer()

from ingestion.worker.upload import upload
from ingestion.worker.consumer import receive_message

app.command()(upload)
@app.command()
def consume():
    """
    Consume document ingestion messages from RabbitMQ and process them.
    """
    try:
        asyncio.run(receive_message())
    except Exception as e:
        typer.echo(f"Error during message consumption: {e}", err=True)
        raise typer.Exit(code=1)