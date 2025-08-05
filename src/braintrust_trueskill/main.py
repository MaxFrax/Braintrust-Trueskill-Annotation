"""Main CLI module for braintrust-trueskill."""

import typer
from typing_extensions import Annotated

app = typer.Typer(
    name="braintrust-trueskill",
    help="Braintrust TrueSkill CLI application",
    add_completion=False,
)


@app.command()
def hello(name: Annotated[str, typer.Option(help="Name to greet")] = "World") -> None:
    """Say hello to someone."""
    typer.echo(f"Hello {name} from braintrust-trueskill!")


@app.command()
def version() -> None:
    """Show version information."""
    from . import __version__

    typer.echo(f"braintrust-trueskill version: {__version__}")


def main() -> None:
    """Entry point for the CLI application."""
    app()


if __name__ == "__main__":
    main()
