"""
main.py
=======
Command-line entry point for the AI Software Engineering Team platform.

Usage:
    python main.py run                 # interactive prompt
    python main.py run "Build a blog"  # one-shot
    python main.py history             # show past runs from memory
    python main.py serve               # launch the FastAPI wrapper
"""
from __future__ import annotations

from typing import Optional

import typer
import uvicorn
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from config import get_settings
from memory.memory_store import get_memory_store
from orchestrator import run_pipeline
from security.security_utils import InputValidationError

app = typer.Typer(help="AI Software Engineering Team -- multi-agent project generator")
console = Console()


@app.command()
def run(description: Optional[str] = typer.Argument(None, help="Natural-language software requirement")) -> None:
    """Run the full 10-agent pipeline against a project description."""
    if not description:
        console.print(Panel.fit("[bold cyan]AI Software Engineering Team[/bold cyan]\nDescribe your software project:"))
        description = Prompt.ask("[bold]> [/bold]")

    try:
        settings = get_settings()
    except EnvironmentError as exc:
        console.print(f"[bold red]Configuration error:[/bold red] {exc}")
        raise typer.Exit(code=1)

    def on_progress(agent_name: str, status: str) -> None:
        if status == "working":
            console.print(f"[yellow]-> {agent_name} working...[/yellow]")
        else:
            console.print(f"[green]OK {agent_name} finished[/green]")

    try:
        console.rule("[bold cyan]Running multi-agent pipeline[/bold cyan]")
        result = run_pipeline(description, settings, console=console, on_progress=on_progress)
    except InputValidationError as exc:
        console.print(f"[bold red]Invalid input:[/bold red] {exc}")
        raise typer.Exit(code=1)
    except Exception as exc:  # noqa: BLE001 - top-level CLI safety net
        console.print(f"[bold red]Pipeline failed:[/bold red] {exc}")
        raise typer.Exit(code=1)

    console.print(Panel.fit(
        f"[bold green]Project generated successfully[/bold green]\n\n"
        f"Name: {result.project_name}\n"
        f"Location: {result.output_directory}/\n"
        f"Files written: {result.files_written}\n\n"
        f"{result.summary}",
        title="Done",
    ))


@app.command()
def history(limit: int = typer.Option(5, help="Number of recent runs to show")) -> None:
    """Show recent runs from long-term memory."""
    records = get_memory_store().recent(limit)
    if not records:
        console.print("[yellow]No past runs found.[/yellow]")
        return
    table = Table(title="Recent Runs")
    table.add_column("Run ID")
    table.add_column("Timestamp")
    table.add_column("Project")
    table.add_column("Output Dir")
    for record in records:
        table.add_row(record["run_id"], record["timestamp"], record["project_name"], record["output_dir"])
    console.print(table)


@app.command()
def serve(host: str = "0.0.0.0", port: int = 8000) -> None:
    """Launch the FastAPI wrapper (POST /generate) for programmatic access."""
    uvicorn.run("api.server:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    app()
