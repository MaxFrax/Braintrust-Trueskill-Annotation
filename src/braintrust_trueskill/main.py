"""Main CLI module for braintrust-trueskill."""

import random

import typer

from .braintrust_utils import get_common_inputs, get_outputs
from .core import (
    RankingData,
    RankingSession,
    format_ranking_display,
    parse_ranking_input,
    validate_ranking,
)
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
            # Create anonymous labels for display instead of showing actual options
            anonymous_options = [f"Output {i}" for i in range(1, len(options) + 1)]
            formatted_result = format_ranking_display(anonymous_options, ranking)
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
    limit: int = typer.Option(
        default=20, help="Limit the number of common inputs to rank"
    ),
) -> None:
    """Rank outputs from different experiments for common inputs."""
    # Run onboarding test first
    if not run_onboarding_test():
        typer.echo("Onboarding test failed. Exiting.")
        raise typer.Exit(1)

    # Load settings and get common inputs
    settings = get_settings(config_path)
    common_inputs_list = get_common_inputs(settings.experiments)

    if not common_inputs_list:
        typer.echo("❌ No common inputs found across experiments.")
        raise typer.Exit(1)

    # Create ranking session to store all rankings for later TrueSkill processing
    ranking_session = RankingSession(experiments=settings.experiments)

    typer.echo(f"\n📋 Ranking Outputs from {len(settings.experiments)} Experiments")
    typer.echo(f"Experiments: {', '.join(settings.experiments)}")
    typer.echo(f"Processing {min(limit, len(common_inputs_list))} common inputs...\n")

    # Process each common input (up to limit)
    for input_idx, common_input in enumerate(common_inputs_list[:limit], 1):
        typer.echo(f"{'=' * 60}")
        typer.echo(f"Input {input_idx}/{min(limit, len(common_inputs_list))}")
        typer.echo(f"{'=' * 60}")
        typer.echo(f"📝 Query: {common_input}")
        typer.echo("")

        # Get outputs for this input from all experiments
        try:
            outputs = get_outputs(common_input)
        except AssertionError as e:
            typer.echo(f"❌ Error getting outputs: {e}")
            continue

        # Create randomized order to prevent bias
        original_indices = list(range(len(outputs)))
        randomized_indices = original_indices.copy()
        random.shuffle(randomized_indices)

        # Create mapping from randomized position to original experiment
        randomized_outputs = [outputs[i] for i in randomized_indices]

        # Display outputs without experiment names (anonymized)
        typer.echo("📊 Outputs to rank:")
        for i, output in enumerate(randomized_outputs, 1):
            typer.echo(f"\n{i}. {output}")

        typer.echo("\n" + "─" * 40)
        typer.echo("🏆 Rank these outputs from best to worst:")
        typer.echo("• Space-separated groups: 1 2 3 4")
        typer.echo(
            "• Use commas for ties: 1,3 2 4 (outputs 1 and 3 tied, then 2, then 4)"
        )

        # Get user ranking for this input
        while True:
            try:
                user_input = typer.prompt("Your ranking")
                success, message, formatted_result = run_ranking_logic(
                    randomized_outputs, user_input
                )

                if success and formatted_result:
                    typer.echo("\n✅ Ranking recorded:")
                    for line in formatted_result:
                        typer.echo(line)

                    # Convert randomized ranking back to original experiment order
                    ranking = parse_ranking_input(user_input, len(settings.experiments))
                    original_ranking = []
                    for rank_group in ranking:
                        original_group = []
                        for randomized_pos in rank_group:
                            # Map from randomized position to original position
                            original_pos = randomized_indices[randomized_pos - 1] + 1
                            original_group.append(original_pos)
                        original_ranking.append(original_group)

                    # Store the ranking using original experiment order
                    ranking_data = RankingData(
                        input_text=common_input,
                        outputs=outputs,  # Original order
                        experiments=settings.experiments,  # Original order
                        ranking=original_ranking,  # Converted back to original order
                    )
                    ranking_session.add_ranking(ranking_data)
                    break
                else:
                    typer.echo(f"❌ {message}")

            except ValueError:
                typer.echo(
                    "❌ Invalid input format. Please use numbers separated by spaces and commas for ties."
                )

        typer.echo("")

    # Display summary
    typer.echo(f"🎉 Completed ranking for {len(ranking_session.rankings)} inputs!")
    typer.echo("💾 Rankings stored for TrueSkill processing...")

    # TODO: In the future, we'll use these rankings for TrueSkill algorithm
    # For now, just show a summary
    typer.echo("\n📈 Summary:")
    for input_text, ranking_data in ranking_session.rankings.items():
        typer.echo(f"• {input_text[:50]}{'...' if len(input_text) > 50 else ''}")
        typer.echo(f"  Ranking: {ranking_data.ranking}")

    # Show experiment performance summary
    experiment_rankings = ranking_session.get_all_experiment_rankings()
    typer.echo("\n🏆 Experiment Performance Summary:")
    for experiment, ranks in experiment_rankings.items():
        if ranks:
            avg_rank = sum(ranks) / len(ranks)
            typer.echo(
                f"• {experiment}: Average rank {avg_rank:.2f} ({len(ranks)} rankings)"
            )
        else:
            typer.echo(f"• {experiment}: No rankings")

    # Note: ranking_session is now stored and available for future TrueSkill processing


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
