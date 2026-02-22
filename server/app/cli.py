"""CLI entry point – sgrep search / sgrep serve."""

from __future__ import annotations

import json
from pathlib import Path

import typer

app = typer.Typer(name="sgrep", help="Simple-grep: lexical retrieval for chat evidence.")


@app.command()
def search(
    query: str = typer.Option(..., "--query", "-q", help="Natural language query"),
    data: Path = typer.Option(..., "--data", "-d", help="Path to jsonl data file"),
    config: Path = typer.Option(None, "--config", "-c", help="Path to YAML config"),
    out: Path = typer.Option(None, "--out", "-o", help="Output path for candidates JSON"),
):
    """Run a Stage A search and print / save results."""
    from .core.pipeline.stage_a import run_stage_a

    result = run_stage_a(query=query, data_path=data, config_path=config)

    payload = result.model_dump()
    text = json.dumps(payload, ensure_ascii=False, indent=2)

    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        typer.echo(f"Results written to {out} ({len(result.candidates)} candidates)")
    else:
        typer.echo(text)


@app.command()
def serve(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Bind host"),
    port: int = typer.Option(8000, "--port", "-p", help="Bind port"),
    reload: bool = typer.Option(False, "--reload", help="Auto-reload on code changes"),
):
    """Start the FastAPI server."""
    import uvicorn

    uvicorn.run(
        "server.app.main:app",
        host=host,
        port=port,
        reload=reload,
    )


def main():
    app()


if __name__ == "__main__":
    main()
