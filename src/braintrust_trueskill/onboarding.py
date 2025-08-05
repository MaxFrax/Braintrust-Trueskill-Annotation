"""Onboarding test module for user training."""

from .core import format_ranking_display, parse_ranking_input, validate_ranking

# Onboarding test configuration
ONBOARDING_TEST_OPTIONS = ["Apple", "Banana", "Cherry"]
ONBOARDING_EXPECTED_ANSWER = "1,3 2"  # Apple and Cherry tied, then Banana


def run_onboarding_test() -> bool:
    """Run onboarding test to ensure user understands ranking format."""
    import typer

    typer.echo("\n🧪 Onboarding Test")
    typer.echo("Before we start, let's practice the ranking format!")
    typer.echo(
        f"Options: {', '.join(f'{i + 1}. {opt}' for i, opt in enumerate(ONBOARDING_TEST_OPTIONS))}"
    )
    typer.echo(
        "Please rank these items where Apple and Cherry should be tied, then Banana."
    )
    typer.echo("Expected format: 1,3 2")

    while True:
        try:
            user_input = typer.prompt("Your ranking")
            ranking = parse_ranking_input(user_input, len(ONBOARDING_TEST_OPTIONS))

            if validate_ranking(ranking, len(ONBOARDING_TEST_OPTIONS)):
                # Check if it matches expected answer
                if user_input.strip() == ONBOARDING_EXPECTED_ANSWER:
                    typer.echo("✅ Correct! You understand the format.")
                    formatted_lines = format_ranking_display(
                        ONBOARDING_TEST_OPTIONS, ranking
                    )
                    for line in formatted_lines:
                        typer.echo(line)
                    return True
                else:
                    typer.echo("❌ That's not the expected answer. Try again!")
                    typer.echo(f"Expected: {ONBOARDING_EXPECTED_ANSWER}")
            else:
                typer.echo("❌ Invalid ranking format. Please try again!")

        except ValueError:
            typer.echo(
                "❌ Invalid input format. Please use numbers separated by spaces and commas for ties."
            )
