from collections.abc import Iterator
from functools import lru_cache
from typing import Any

import braintrust

from .settings import get_settings


@lru_cache(maxsize=100)
def get_experiment_spans_iterator(
    experiment_name: str,
) -> Iterator[Any]:
    """
    Create a lazy iterator for experiment spans.

    Args:
        experiment_name: Name of the experiment to retrieve spans from

    Yields:
        Individual span records from the experiment
    """
    # Initialize experiment using SETTINGS configuration (read-only mode)
    experiment = braintrust.init(
        project=get_settings().project_name,
        experiment=experiment_name,
        update=False,
        open=True,
        api_key=get_settings().api_key.get_secret_value(),
    )

    # Yield spans one by one without loading all into memory
    return experiment.as_dataset()


def get_common_inputs(experiments: list[str]) -> list[str]:
    """
    Get the common inputs for a list of experiments.

    Args:
        experiments: List of experiment names

    Returns:
        List of common inputs
    """
    common_inputs = set()
    for experiment in experiments:
        for span in get_experiment_spans_iterator(experiment):
            if isinstance(span["input"], dict):
                common_inputs.add(span["input"][get_settings().input_key])
            else:
                common_inputs.add(span["input"])
    return list(common_inputs)
