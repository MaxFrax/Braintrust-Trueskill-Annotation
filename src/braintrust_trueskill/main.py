"""Main CLI module for braintrust-trueskill."""

import typer

from .braintrust_utils import get_common_inputs
from .core import format_ranking_display, parse_ranking_input, validate_ranking
from .onboarding import run_onboarding_test
from .settings import get_settings

app = typer.Typer(
    name="braintrust-trueskill",
    help="Braintrust TrueSkill CLI application",
    add_completion=False,
)


def run_ranking_logic(
    options: list[str], user_input: str
) -> tuple[bool, str, list[str] | None]:
    """Run ranking logic, returning (success, message, formatted_result)."""
    try:
        ranking = parse_ranking_input(user_input, len(options))

        if validate_ranking(ranking, len(options)):
            formatted_result = format_ranking_display(options, ranking)
            return True, "Ranking successful", formatted_result
        else:
            return (
                False,
                "Invalid ranking. Please ensure all options are included exactly once.",
                None,
            )

    except ValueError:
        return (
            False,
            "Invalid input format. Please use numbers separated by spaces and commas for ties.",
            None,
        )


# CLI Interface functions
def display_ranking(options: list[str], ranking: list[list[int]]) -> None:
    """Display the final ranking grouped by rank."""
    formatted_lines = format_ranking_display(options, ranking)
    for line in formatted_lines:
        typer.echo(line)


@app.command()
def rank(
    config_path: str = typer.Option(
        "config.yaml", "--config", "-c", help="Path to the YAML configuration file"
    ),
) -> None:
    """Rank a list of options with support for ties."""
    # Run onboarding test first
    if not run_onboarding_test():
        typer.echo("Onboarding test failed. Exiting.")
        raise typer.Exit(1)

    # Main ranking with mocked data
    options = ["Option A", "Option B", "Option C", "Option D"]

    typer.echo("\n📋 Main Ranking")
    typer.echo("Now rank the following options:")
    for i, option in enumerate(options, 1):
        typer.echo(f"{i}. {option}")

    typer.echo("\nEnter your ranking using the format:")
    typer.echo("• Space-separated groups: 1 2 3 4")
    typer.echo(
        "• Use commas for ties: 1,3 2 4 (Option 1 and 3 tied, then Option 2, then Option 4)"
    )

    while True:
        try:
            user_input = typer.prompt("Your ranking")
            success, message, formatted_result = run_ranking_logic(options, user_input)

            if success and formatted_result:
                for line in formatted_result:
                    typer.echo(line)
                break
            else:
                typer.echo(f"❌ {message}")

        except ValueError:
            typer.echo(
                "❌ Invalid input format. Please use numbers separated by spaces and commas for ties."
            )


@app.command()
def common_inputs(
    config_path: str = typer.Option(
        "config.yaml", "--config", "-c", help="Path to the YAML configuration file"
    ),
    limit: int = typer.Option(
        default=20,
        help="Limit the number of common inputs to show",
    ),
) -> None:
    """Show common inputs for a list of experiments."""

    settings = get_settings(config_path)
    common_inputs = get_common_inputs(settings.experiments)
    total_count = len(common_inputs)

    typer.echo(f"\n📋 Common inputs ({total_count} total):")

    for i, input_text in enumerate(common_inputs[:limit], 1):
        typer.echo(f"{i}. {input_text}")

    if total_count > limit:
        typer.echo(
            f"\n... and {total_count - limit} more inputs (use --limit to show more)"
        )


@app.command()
def version() -> None:
    """Show version information."""
    from . import __version__

    typer.echo(f"braintrust-trueskill version: {__version__}")


@app.command()
def config(
    config_path: str = typer.Option(
        "config.yaml", "--config", "-c", help="Path to the YAML configuration file"
    ),
) -> None:
    """Show current Braintrust configuration."""
    try:
        settings = get_settings(config_path)
        typer.echo("🔧 Braintrust Configuration:")
        typer.echo(f"Config file: {config_path}")
        typer.echo(f"Settings: {settings}")
        if settings.experiments:
            typer.echo("📊 Configured experiments:")
            for i, exp in enumerate(settings.experiments, 1):
                typer.echo(f"  {i}. {exp}")
        else:
            typer.echo("📊 No experiments configured")
    except Exception as e:
        typer.echo(f"❌ Error loading configuration from {config_path}: {e}")
        typer.echo(
            "💡 Make sure to set BRAINTRUST_API_KEY environment variable or create a .env file"
        )


def main() -> None:
    """Entry point for the CLI application."""
    app()


if __name__ == "__main__":
    main()
