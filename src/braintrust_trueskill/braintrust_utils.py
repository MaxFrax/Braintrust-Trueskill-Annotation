from collections.abc import Iterator
from functools import lru_cache

import braintrust
from braintrust.logger import ExperimentEvent
from pydantic import BaseModel

from .settings import get_settings


class ExperimentRecord(BaseModel):
    input: dict[str, str] | str
    expected: dict[str, str] | str
    output: dict[str, str] | str
    tags: list[str]
    metadata: dict
    id: str
    _xact_id: str

    def get_input(self) -> str:
        key = get_settings().input_key
        if isinstance(self.input, str):
            return self.input

        if key is None:
            raise ValueError("Key is required for dictionary input")

        return self.input[key]

    def get_output(self) -> str:
        key = get_settings().output_key
        if isinstance(self.output, str):
            return self.output

        if key is None:
            raise ValueError("Key is required for dictionary output")

        return self.output[key]


class ExperimentRootSpansIterator:
    def __init__(self, iterator: Iterator[ExperimentEvent]):
        self.iterator = iterator

    def __iter__(self) -> "ExperimentRootSpansIterator":
        return self

    def __next__(self) -> ExperimentRecord:
        while True:
            value = next(self.iterator)
            if value["root_span_id"] != value["span_id"]:
                continue

            output, expected = value.get("output"), value.get("expected")
            # Handle type conversions for ExperimentRecord
            tags = value.get("tags")
            if tags is None:
                tags = []
            elif not isinstance(tags, list):
                tags = list(tags) if hasattr(tags, "__iter__") else []

            metadata = value.get("metadata")
            if metadata is None or not isinstance(metadata, dict):
                metadata = {}
            ret = ExperimentRecord(
                input=value.get("input") or "",
                output=output or "",
                expected=expected or "",
                tags=tags,
                metadata=dict(metadata),  # Explicit cast to dict
                id=value["id"],
                _xact_id=value["_xact_id"],
            )
            return ret


@lru_cache(maxsize=100)
def get_experiment_spans_iterator(
    experiment_name: str,
) -> list[ExperimentRecord]:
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
    return list(ExperimentRootSpansIterator(experiment.fetch()))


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
            if isinstance(span.input, dict):
                common_inputs.add(span.get_input())
            else:
                common_inputs.add(span.input)
    return list(common_inputs)


def get_outputs(input: str) -> list[str]:
    """
    Get the outputs for a given input.
    """
    outputs = []

    for experiment in get_settings().experiments:
        for span in get_experiment_spans_iterator(experiment):
            if isinstance(span.input, dict) and span.get_input() == input:
                outputs.append(span.get_output())
            elif span.input == input:
                outputs.append(span.get_output())

    assert len(outputs) == len(get_settings().experiments), (
        f"{len(get_settings().experiments) - len(outputs)} experiments do not have an output for: {input}"
    )

    return outputs
