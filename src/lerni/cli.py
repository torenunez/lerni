"""CLI entry point for Lerni."""

import typer
from rich.console import Console

from .db import init_db

# Create main app
app = typer.Typer(
    name="lerni",
    help="Lerni - Learn deeply, remember permanently",
    no_args_is_help=True,
    rich_markup_mode="rich",
)

# Create concept subcommand group
concept_app = typer.Typer(
    help="Manage concepts in the knowledge graph",
    no_args_is_help=True,
)

console = Console()


# Commands that must not touch the admin tool's database.
_NO_DB_COMMANDS = {"serve", "student", "logs", "feedback", "map", "backup", "stats", "ledger",
                   "audit"}


@app.callback()
def main_callback(ctx: typer.Context):
    """Initialize the admin database on first run (not for the student app's commands)."""
    if ctx.invoked_subcommand not in _NO_DB_COMMANDS:
        init_db()


# Import and register commands after app is created to avoid circular imports
def register_commands():
    """Register all command modules."""
    from .commands import (
        audit,
        backup,
        feedback,
        ledger,
        logs,
        notify,
        organize,
        question,
        race,
        reading,
        review,
        serve,
        service,
        stats,
        student,
    )
    from .commands import map as map_cmd  # `map` would shadow the builtin

    # Question commands (at root level)
    app.command("new")(question.new_question)
    app.command("edit")(question.edit_question)
    app.command("snapshot")(question.snapshot_question)
    app.command("show")(question.show_question)
    app.command("history")(question.question_history)
    app.command("delete")(question.delete_question)

    # Review commands
    app.command("review")(review.review_cmd)
    app.command("skip")(review.skip_cmd)
    app.command("today")(review.today_cmd)

    # Organization commands
    app.command("list")(organize.list_cmd)
    app.command("search")(organize.search_cmd)
    app.command("assign")(organize.assign_cmd)
    app.command("meta")(organize.meta_cmd)

    # Concept commands (subgroup)
    concept_app.command("new")(organize.concept_new)
    concept_app.command("list")(organize.concept_list)
    concept_app.command("show")(organize.concept_show)
    concept_app.command("link")(organize.concept_link)
    concept_app.command("unlink")(organize.concept_unlink)
    concept_app.command("delete")(organize.concept_delete)
    app.add_typer(concept_app, name="concept")

    # Notification commands
    app.command("notify")(notify.notify_cmd)

    # Student app
    app.command("serve")(serve.serve_cmd)
    app.add_typer(service.service_app, name="service")
    app.add_typer(student.student_app, name="student")
    app.command("logs")(logs.logs_cmd)
    app.add_typer(ledger.ledger_app, name="ledger")
    app.add_typer(audit.audit_app, name="audit")
    app.add_typer(feedback.feedback_app, name="feedback")
    app.add_typer(map_cmd.map_app, name="map")
    app.add_typer(backup.backup_app, name="backup")
    app.add_typer(race.race_app, name="race")
    app.add_typer(reading.reading_app, name="reading")
    app.command("stats")(stats.stats_cmd)


# Register commands
register_commands()


def main():
    """Entry point for the CLI."""
    app()


def study_alias() -> None:
    """Deprecated ``study`` entry point, kept so old scripts keep working.

    Prints a notice to stderr, then runs the ``lerni`` app unchanged.

    Example:
        ``study today`` behaves like ``lerni today``.
    """
    typer.echo("Note: `study` is deprecated; use `lerni`.", err=True)
    app(prog_name="lerni")


if __name__ == "__main__":
    main()
