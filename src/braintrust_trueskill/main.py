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
    rankings_file: str = typer.Option(
        "rankings.json", "--rankings-file", "-r", help="File to save rankings data"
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

    # Check if rankings file already exists and offer to resume
    from pathlib import Path

    rankings_path = Path(rankings_file)
    ranking_session = None
    start_from_index = 0

    if rankings_path.exists():
        try:
            existing_session = RankingSession.load_from_file(rankings_file)
            if existing_session.experiments == settings.experiments:
                resume = typer.confirm(
                    f"📂 Found existing rankings file with {len(existing_session.rankings)} completed rankings. "
                    f"Resume from where you left off?"
                )
                if resume:
                    ranking_session = existing_session
                    # Find which inputs have already been completed
                    completed_inputs = set(ranking_session.rankings.keys())
                    start_from_index = len(
                        [
                            inp
                            for inp in common_inputs_list[:limit]
                            if inp in completed_inputs
                        ]
                    )
                    typer.echo(
                        f"🔄 Resuming from input {start_from_index + 1}/{min(limit, len(common_inputs_list))}"
                    )
                else:
                    typer.echo("🆕 Starting fresh ranking session...")
            else:
                typer.echo(
                    "⚠️  Existing rankings file has different experiments. Starting fresh..."
                )
        except Exception as e:
            typer.echo(
                f"⚠️  Could not load existing rankings file: {e}. Starting fresh..."
            )

    # Create new session if not resuming
    if ranking_session is None:
        ranking_session = RankingSession(experiments=settings.experiments)

    typer.echo(f"\n📋 Ranking Outputs from {len(settings.experiments)} Experiments")
    typer.echo(f"Experiments: {', '.join(settings.experiments)}")
    typer.echo(f"Processing {min(limit, len(common_inputs_list))} common inputs...\n")

    # Process each common input (up to limit), skipping already completed ones
    for input_idx, common_input in enumerate(common_inputs_list[:limit], 1):
        # Skip if this input has already been ranked (when resuming)
        if common_input in ranking_session.rankings:
            typer.echo(
                f"⏭️  Skipping input {input_idx}/{min(limit, len(common_inputs_list))} (already completed)"
            )
            continue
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

                    # Save progress incrementally after each ranking
                    try:
                        ranking_session.save_to_file(rankings_file)
                        typer.echo(
                            f"💾 Progress saved ({len(ranking_session.rankings)} rankings completed)"
                        )
                    except Exception as e:
                        typer.echo(f"⚠️  Warning: Could not save progress: {e}")

                    break
                else:
                    typer.echo(f"❌ {message}")

            except ValueError:
                typer.echo(
                    "❌ Invalid input format. Please use numbers separated by spaces and commas for ties."
                )

        typer.echo("")

    # Final save and summary
    typer.echo("🎉 Completed ranking session!")
    typer.echo(f"📊 Total rankings: {len(ranking_session.rankings)} inputs")

    # Ensure final save (in case of any issues during incremental saves)
    try:
        ranking_session.save_to_file(rankings_file)
        typer.echo(f"✅ All rankings saved to {rankings_file}")
    except Exception as e:
        typer.echo(f"❌ Error saving final rankings: {e}")
        raise typer.Exit(1) from e

    # Calculate TrueSkill ratings
    typer.echo("\n🧮 Calculating TrueSkill ratings...")
    try:
        leaderboard = ranking_session.get_trueskill_leaderboard()

        typer.echo("\n🏆 Final TrueSkill Leaderboard:")
        typer.echo("=" * 80)
        typer.echo(
            f"{'Rank':<6} {'Experiment':<30} {'Rating (μ±σ)':<20} {'Conservative':<15}"
        )
        typer.echo("-" * 80)

        for rank, (exp_name, rating, conservative_skill) in enumerate(leaderboard, 1):
            typer.echo(
                f"{rank:<6} {exp_name:<30} "
                f"{rating.mu:.2f}±{rating.sigma:.2f}{'':>6} {conservative_skill:.2f}"
            )

        typer.echo("=" * 80)
        typer.echo("💡 Conservative skill = μ - 3σ (lower bound with 99.7% confidence)")

    except Exception as e:
        typer.echo(f"❌ Error calculating TrueSkill ratings: {e}")
        # Still show basic summary even if TrueSkill fails

    # Show basic experiment performance summary
    experiment_rankings = ranking_session.get_all_experiment_rankings()
    typer.echo("\n📊 Basic Performance Summary:")
    for experiment, ranks in experiment_rankings.items():
        if ranks:
            avg_rank = sum(ranks) / len(ranks)
            typer.echo(
                f"• {experiment}: Average rank {avg_rank:.2f} ({len(ranks)} rankings)"
            )
        else:
            typer.echo(f"• {experiment}: No rankings")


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
def progress(
    rankings_file: str = typer.Option(
        "rankings.json", "--rankings-file", "-r", help="Rankings file to check progress"
    ),
    config_path: str = typer.Option(
        "config.yaml", "--config", "-c", help="Path to the YAML configuration file"
    ),
    limit: int = typer.Option(default=20, help="Limit used for the ranking session"),
) -> None:
    """Show progress of current ranking session."""
    from pathlib import Path

    rankings_path = Path(rankings_file)
    if not rankings_path.exists():
        typer.echo(f"❌ No rankings file found at {rankings_file}")
        typer.echo("💡 Run 'braintrust-trueskill rank' to start a ranking session")
        raise typer.Exit(1)

    try:
        # Load current session
        ranking_session = RankingSession.load_from_file(rankings_file)

        # Get settings to check total inputs
        settings = get_settings(config_path)
        common_inputs_list = get_common_inputs(settings.experiments)
        total_inputs = min(limit, len(common_inputs_list))
        completed_count = len(ranking_session.rankings)

        typer.echo("📊 Ranking Progress Report")
        typer.echo("=" * 50)
        typer.echo(f"📁 File: {rankings_file}")
        typer.echo(f"🧪 Experiments: {len(ranking_session.experiments)}")
        typer.echo(f"✅ Completed: {completed_count}/{total_inputs} inputs")
        typer.echo(f"📈 Progress: {(completed_count / total_inputs * 100):.1f}%")

        if completed_count < total_inputs:
            remaining = total_inputs - completed_count
            typer.echo(f"⏳ Remaining: {remaining} inputs")
            typer.echo("💡 Run 'braintrust-trueskill rank' to continue")
        else:
            typer.echo("🎉 All inputs completed!")
            typer.echo(
                "💡 Run 'braintrust-trueskill show-rankings' to see TrueSkill results"
            )

        # Show completed inputs
        if completed_count > 0:
            typer.echo("\n📝 Completed inputs:")
            for i, input_text in enumerate(ranking_session.rankings.keys(), 1):
                preview = (
                    input_text[:60] + "..." if len(input_text) > 60 else input_text
                )
                typer.echo(f"  {i}. {preview}")

    except Exception as e:
        typer.echo(f"❌ Error reading rankings file: {e}")
        raise typer.Exit(1) from e


@app.command()
def show_rankings(
    rankings_file: str = typer.Option(
        "rankings.json", "--rankings-file", "-r", help="Saved rankings file to load"
    ),
) -> None:
    """Load and display TrueSkill rankings from a saved file."""
    try:
        # Load ranking session from file
        typer.echo(f"📂 Loading rankings from {rankings_file}...")
        ranking_session = RankingSession.load_from_file(rankings_file)

        typer.echo(f"✅ Loaded {len(ranking_session.rankings)} rankings")

        # Calculate and display TrueSkill leaderboard
        typer.echo("\n🧮 Calculating TrueSkill ratings...")
        leaderboard = ranking_session.get_trueskill_leaderboard()

        typer.echo("\n🏆 TrueSkill Leaderboard:")
        typer.echo("=" * 80)
        typer.echo(
            f"{'Rank':<6} {'Experiment':<30} {'Rating (μ±σ)':<20} {'Conservative':<15}"
        )
        typer.echo("-" * 80)

        for rank, (exp_name, rating, conservative_skill) in enumerate(leaderboard, 1):
            typer.echo(
                f"{rank:<6} {exp_name:<30} "
                f"{rating.mu:.2f}±{rating.sigma:.2f}{'':>6} {conservative_skill:.2f}"
            )

        typer.echo("=" * 80)
        typer.echo("💡 Conservative skill = μ - 3σ (lower bound with 99.7% confidence)")

        # Show basic stats
        typer.echo(
            f"\n📊 Summary: {len(ranking_session.experiments)} experiments, {len(ranking_session.rankings)} inputs ranked"
        )

    except FileNotFoundError:
        typer.echo(f"❌ Rankings file not found: {rankings_file}")
        typer.echo("💡 Run 'braintrust-trueskill rank' first to generate rankings")
        raise typer.Exit(1) from None
    except Exception as e:
        typer.echo(f"❌ Error loading rankings: {e}")
        raise typer.Exit(1) from e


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
