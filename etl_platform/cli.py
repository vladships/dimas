#!/usr/bin/env python3
"""ETL Platform CLI tool."""
import typer
from typing import Optional
from rich.console import Console
from rich.table import Table
from rich import print as rprint

from app.core.config import settings
from app.db.base import SessionLocal
from app.pipelines import list_pipelines, get_pipeline_config, PipelineRunner
from app.models import ETLJobRun, ETLCheckpoint
from app.utils import setup_logging

# Setup logging
setup_logging()

# Create CLI app
cli = typer.Typer(help="ETL Platform CLI - Manage and run data pipelines")
console = Console()


@cli.command("run")
def run_pipeline(
    pipeline_name: str = typer.Argument(..., help="Name of the pipeline to run"),
    mode: Optional[str] = typer.Option(None, "--mode", "-m", help="Override mode (full/incremental)"),
):
    """Run a pipeline."""
    config = get_pipeline_config(pipeline_name)

    if not config:
        console.print(f"[red]Error: Pipeline not found: {pipeline_name}[/red]")
        raise typer.Exit(code=1)

    if not config.enabled:
        console.print(f"[yellow]Warning: Pipeline is disabled: {pipeline_name}[/yellow]")
        if not typer.confirm("Continue anyway?"):
            raise typer.Exit(code=0)

    run_mode = mode or config.mode
    console.print(f"[cyan]Running pipeline: {pipeline_name} (mode: {run_mode})[/cyan]")

    # Create session and runner
    session = SessionLocal()

    try:
        runner = PipelineRunner(session)
        result = runner.run_pipeline(pipeline_name, run_mode, "cli")

        if result["status"] == "succeeded":
            console.print(f"[green]Pipeline completed successfully![/green]")
            console.print(f"Job Run ID: {result['job_run_id']}")
            console.print(f"Duration: {result['duration_ms'] / 1000.0:.2f}s")

            if "stats" in result:
                stats = result["stats"]
                console.print(f"Records extracted: {stats.get('records_extracted', 0)}")
                console.print(f"Records inserted: {stats.get('records_inserted', 0)}")
                console.print(f"Records updated: {stats.get('records_updated', 0)}")
                console.print(f"Records failed: {stats.get('records_failed', 0)}")
        else:
            console.print(f"[red]Pipeline failed![/red]")
            console.print(f"Error: {result.get('error', 'Unknown error')}")
            raise typer.Exit(code=1)

    finally:
        session.close()


@cli.command("list-pipelines")
def list_all_pipelines():
    """List all configured pipelines."""
    pipelines = list_pipelines()

    table = Table(title="Configured Pipelines")
    table.add_column("Name", style="cyan")
    table.add_column("Source", style="green")
    table.add_column("Sink", style="yellow")
    table.add_column("Mode", style="magenta")
    table.add_column("Schedule", style="blue")
    table.add_column("Status", style="white")

    for pipeline in pipelines:
        source = f"{pipeline.source_type}.{pipeline.source_resource}"
        schedule = pipeline.schedule_cron or "Manual"
        status = "✓ Enabled" if pipeline.enabled else "✗ Disabled"

        table.add_row(
            pipeline.name,
            source,
            pipeline.sink_table,
            pipeline.mode,
            schedule,
            status,
        )

    console.print(table)


@cli.command("show-jobs")
def show_jobs(
    status: Optional[str] = typer.Option(None, "--status", "-s", help="Filter by status"),
    limit: int = typer.Option(20, "--limit", "-l", help="Maximum number of results"),
):
    """Show recent job runs."""
    session = SessionLocal()

    try:
        query = session.query(ETLJobRun)

        if status:
            query = query.filter(ETLJobRun.status == status)

        job_runs = query.order_by(ETLJobRun.created_at.desc()).limit(limit).all()

        table = Table(title="Recent Job Runs")
        table.add_column("ID", style="cyan")
        table.add_column("Pipeline", style="green")
        table.add_column("Status", style="yellow")
        table.add_column("Mode", style="magenta")
        table.add_column("Records", style="blue")
        table.add_column("Duration", style="white")

        for run in job_runs:
            status_color = {
                "succeeded": "green",
                "failed": "red",
                "running": "yellow",
                "pending": "gray",
            }.get(run.status, "white")

            duration = f"{run.duration_ms / 1000.0:.2f}s" if run.duration_ms else "-"

            table.add_row(
                str(run.id),
                run.job_name,
                f"[{status_color}]{run.status}[/{status_color}]",
                run.mode,
                str(run.records_extracted),
                duration,
            )

        console.print(table)

    finally:
        session.close()


@cli.command("show-checkpoints")
def show_checkpoints():
    """Show checkpoint information for all pipelines."""
    session = SessionLocal()

    try:
        checkpoints = session.query(ETLCheckpoint).order_by(ETLCheckpoint.updated_at.desc()).all()

        table = Table(title="Pipeline Checkpoints")
        table.add_column("Pipeline", style="cyan")
        table.add_column("Type", style="green")
        table.add_column("Value", style="yellow")
        table.add_column("Updated", style="blue")

        for cp in checkpoints:
            table.add_row(
                cp.job_name,
                cp.checkpoint_type,
                cp.checkpoint_value[:50] + "..." if len(cp.checkpoint_value) > 50 else cp.checkpoint_value,
                cp.updated_at.strftime("%Y-%m-%d %H:%M:%S"),
            )

        console.print(table)

    finally:
        session.close()


@cli.command("info")
def show_info():
    """Show system information."""
    rprint(f"[bold cyan]ETL Platform[/bold cyan]")
    rprint(f"Version: {settings.app_version}")
    rprint(f"Environment: {settings.environment}")
    rprint(f"")
    rprint(f"[bold]Database:[/bold]")
    rprint(f"  Host: {settings.postgres_host}:{settings.postgres_port}")
    rprint(f"  Database: {settings.postgres_db}")
    rprint(f"")
    rprint(f"[bold]Redis:[/bold]")
    rprint(f"  Host: {settings.redis_host}:{settings.redis_port}")
    rprint(f"")
    rprint(f"[bold]API:[/bold]")
    rprint(f"  Host: {settings.api_host}:{settings.api_port}")


if __name__ == "__main__":
    cli()
