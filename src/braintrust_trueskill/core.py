"""Core business logic for ranking functionality."""

from pathlib import Path

from pydantic import BaseModel, Field


class RankingData(BaseModel):
    """Data structure for storing ranking results for a single input."""

    input_text: str = Field(description="The original input/query text")
    outputs: list[str] = Field(description="List of outputs from each experiment")
    experiments: list[str] = Field(
        description="List of experiment names corresponding to outputs"
    )
    ranking: list[list[int]] = Field(
        description="Ranking groups (1-based indices, inner lists are ties)"
    )

    def get_experiment_rankings(self) -> dict[str, int]:
        """Get a mapping of experiment name to its rank position."""
        experiment_ranks = {}
        for rank, group in enumerate(self.ranking, 1):
            for idx in group:
                experiment_name = self.experiments[idx - 1]  # Convert to 0-based index
                experiment_ranks[experiment_name] = rank
        return experiment_ranks


class RankingSession(BaseModel):
    """Collection of ranking data for multiple inputs."""

    rankings: dict[str, RankingData] = Field(
        default_factory=dict, description="Rankings keyed by input text"
    )
    experiments: list[str] = Field(
        description="List of all experiments in this session"
    )

    def add_ranking(self, ranking_data: RankingData) -> None:
        """Add a ranking data entry."""
        self.rankings[ranking_data.input_text] = ranking_data

    def get_all_experiment_rankings(self) -> dict[str, list[int]]:
        """Get all rankings for each experiment across all inputs."""
        experiment_rankings: dict[str, list[int]] = {
            exp: [] for exp in self.experiments
        }

        for ranking_data in self.rankings.values():
            exp_ranks = ranking_data.get_experiment_rankings()
            for exp in self.experiments:
                if exp in exp_ranks:
                    experiment_rankings[exp].append(exp_ranks[exp])

        return experiment_rankings

    def save_to_file(self, filepath: Path | str) -> None:
        """Save the ranking session to a JSON file."""
        filepath = Path(filepath)
        with filepath.open("w") as f:
            f.write(self.model_dump_json(indent=2))

    @classmethod
    def load_from_file(cls, filepath: Path | str) -> "RankingSession":
        """Load a ranking session from a JSON file."""
        filepath = Path(filepath)
        with filepath.open("r") as f:
            data = f.read()
        return cls.model_validate_json(data)


def parse_ranking_input(input_str: str, num_options: int) -> list[list[int]]:
    """Parse ranking input string into list of rank groups."""
    try:
        # Split by spaces to get rank groups
        groups = input_str.strip().split()

        # Handle empty string case
        if not groups:
            raise ValueError("Invalid input format")

        ranking = []

        for group in groups:
            # Split by commas to get tied items
            tied_items = [int(x.strip()) for x in group.split(",")]
            ranking.append(tied_items)

        return ranking
    except ValueError:
        raise ValueError("Invalid input format") from None


def validate_ranking(ranking: list[list[int]], num_options: int) -> bool:
    """Validate that ranking is complete and valid."""
    # Flatten ranking to get all indices
    all_indices = [idx for group in ranking for idx in group]

    # Check all indices are within range (1-based indexing)
    if not all(1 <= idx <= num_options for idx in all_indices):
        return False

    # Check all indices are unique
    if len(all_indices) != len(set(all_indices)):
        return False

    # Check all options are included
    if set(all_indices) != set(range(1, num_options + 1)):
        return False

    return True


def format_ranking_display(options: list[str], ranking: list[list[int]]) -> list[str]:
    """Format the ranking for display, returning a list of formatted strings."""
    lines = ["Final Ranking:"]
    for rank, group in enumerate(ranking, 1):
        if len(group) == 1:
            lines.append(f"{rank}. {options[group[0] - 1]}")
        else:
            tied_options = [options[idx - 1] for idx in group]
            lines.append(f"{rank}. (tie) {', '.join(tied_options)}")
    return lines
