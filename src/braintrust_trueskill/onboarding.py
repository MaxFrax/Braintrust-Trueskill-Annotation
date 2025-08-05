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

    typer.echo("\nOptions:")
    for i, option in enumerate(ONBOARDING_TEST_OPTIONS, 1):
        typer.echo(f"  {i}. {option}")

    typer.echo(
        "\nPlease rank these items where Apple and Cherry should be tied, then Banana."
    )

    # Add detailed explanation of the ranking format
    typer.echo("\n📝 How to format your ranking:")
    typer.echo("• Use numbers corresponding to the options (1, 2, 3, etc.)")
    typer.echo("• Separate different ranks with spaces")
    typer.echo("• Use commas to group items with the same rank (ties)")
    typer.echo("• Each option number must appear exactly once")
    typer.echo("\n💡 Examples:")
    typer.echo("  • '1 2 3' = Option 1 first, Option 2 second, Option 3 third")
    typer.echo("  • '1,2 3' = Options 1 and 2 tied for first, Option 3 second")
    typer.echo("  • '1 2,3' = Option 1 first, Options 2 and 3 tied for second")
    typer.echo("\n🎯 Your task: Rank Apple and Cherry as tied, then Banana")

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
            else:
                typer.echo("❌ Invalid ranking format. Please try again!")

        except ValueError:
            typer.echo(
                "❌ Invalid input format. Please use numbers separated by spaces and commas for ties."
            )
