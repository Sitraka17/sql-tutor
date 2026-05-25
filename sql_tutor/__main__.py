"""Entry point for sql-tutor CLI."""
from __future__ import annotations
import typer
from sql_tutor.app import SQLTutorApp

cli = typer.Typer(help="SQL Tutor — Quantitative Finance, Durham Business School")

@cli.command()
def main(
    student: str = typer.Option("student", "--student", "-s", help="Your name (used for progress tracking)"),
    reset: bool = typer.Option(False, "--reset", help="Reset all progress for this student"),
) -> None:
    """Launch the interactive SQL learning TUI."""
    from sql_tutor.progress import ProgressTracker
    if reset:
        tracker = ProgressTracker(student)
        tracker.reset()
        typer.echo(f"Progress reset for '{student}'.")
        raise typer.Exit()
    app = SQLTutorApp(student_name=student)
    app.run()

if __name__ == "__main__":
    cli()
