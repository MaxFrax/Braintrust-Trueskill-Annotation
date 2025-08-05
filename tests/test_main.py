"""Tests for the main CLI module."""

from typer.testing import CliRunner

from braintrust_trueskill.main import app

runner = CliRunner()


def test_hello_default() -> None:
    """Test hello command with default name."""
    result = runner.invoke(app, ["hello"])
    assert result.exit_code == 0
    assert "Hello World from braintrust-trueskill!" in result.stdout


def test_hello_with_name() -> None:
    """Test hello command with custom name."""
    result = runner.invoke(app, ["hello", "--name", "Alice"])
    assert result.exit_code == 0
    assert "Hello Alice from braintrust-trueskill!" in result.stdout


def test_version() -> None:
    """Test version command."""
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "braintrust-trueskill version: 0.1.0" in result.stdout
