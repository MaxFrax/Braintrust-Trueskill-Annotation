"""Core business logic for ranking functionality."""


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
