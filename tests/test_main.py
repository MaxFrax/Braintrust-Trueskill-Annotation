"""Tests for the main module."""

import pytest

from braintrust_trueskill.core import (
    format_ranking_display,
    parse_ranking_input,
    validate_ranking,
)


class TestParseRankingInput:
    """Test cases for parse_ranking_input function."""

    def test_valid_simple_ranking(self):
        """Test parsing a simple ranking without ties."""
        result = parse_ranking_input("1 2 3 4", 4)
        assert result == [[1], [2], [3], [4]]

    def test_valid_ranking_with_ties(self):
        """Test parsing a ranking with ties."""
        result = parse_ranking_input("1,3 2 4", 4)
        assert result == [[1, 3], [2], [4]]

    def test_valid_ranking_multiple_ties(self):
        """Test parsing a ranking with multiple ties."""
        result = parse_ranking_input("1,3 2,4", 4)
        assert result == [[1, 3], [2, 4]]

    def test_valid_ranking_with_whitespace(self):
        """Test parsing a ranking with extra whitespace."""
        result = parse_ranking_input("  1,3  2  4  ", 4)
        assert result == [[1, 3], [2], [4]]

    def test_invalid_format_non_numeric(self):
        """Test parsing fails with non-numeric input."""
        with pytest.raises(ValueError, match="Invalid input format"):
            parse_ranking_input("1 a 3 4", 4)

    def test_invalid_format_empty_string(self):
        """Test parsing fails with empty string."""
        with pytest.raises(ValueError, match="Invalid input format"):
            parse_ranking_input("", 4)

    def test_invalid_format_only_commas(self):
        """Test parsing fails with only commas."""
        with pytest.raises(ValueError, match="Invalid input format"):
            parse_ranking_input("1,,3 2 4", 4)


class TestValidateRanking:
    """Test cases for validate_ranking function."""

    def test_valid_complete_ranking(self):
        """Test validation of a complete, valid ranking."""
        ranking = [[1], [2], [3], [4]]
        assert validate_ranking(ranking, 4) is True

    def test_valid_ranking_with_ties(self):
        """Test validation of a ranking with ties."""
        ranking = [[1, 3], [2], [4]]
        assert validate_ranking(ranking, 4) is True

    def test_invalid_ranking_missing_options(self):
        """Test validation fails when options are missing."""
        ranking = [[1], [2], [3]]  # Missing option 4
        assert validate_ranking(ranking, 4) is False

    def test_invalid_ranking_duplicate_options(self):
        """Test validation fails when options are duplicated."""
        ranking = [[1], [2], [3], [1]]  # Option 1 appears twice
        assert validate_ranking(ranking, 4) is False

    def test_invalid_ranking_out_of_range(self):
        """Test validation fails when options are out of range."""
        ranking = [[1], [2], [3], [5]]  # Option 5 is out of range for 4 options
        assert validate_ranking(ranking, 4) is False

    def test_invalid_ranking_zero_index(self):
        """Test validation fails when using zero-based indexing."""
        ranking = [[0], [1], [2], [3]]  # Option 0 is invalid (1-based indexing)
        assert validate_ranking(ranking, 4) is False

    def test_invalid_ranking_negative_index(self):
        """Test validation fails with negative indices."""
        ranking = [[1], [2], [3], [-1]]
        assert validate_ranking(ranking, 4) is False

    def test_valid_ranking_all_tied(self):
        """Test validation of a ranking where all options are tied."""
        ranking = [[1, 2, 3, 4]]
        assert validate_ranking(ranking, 4) is True


class TestFormatRankingDisplay:
    """Test cases for format_ranking_display function."""

    def test_format_simple_ranking(self):
        """Test formatting a simple ranking without ties."""
        options = ["Option A", "Option B", "Option C", "Option D"]
        ranking = [[1], [2], [3], [4]]
        result = format_ranking_display(options, ranking)

        expected = [
            "Final Ranking:",
            "1. Option A",
            "2. Option B",
            "3. Option C",
            "4. Option D",
        ]
        assert result == expected

    def test_format_ranking_with_ties(self):
        """Test formatting a ranking with ties."""
        options = ["Option A", "Option B", "Option C", "Option D"]
        ranking = [[1, 3], [2], [4]]
        result = format_ranking_display(options, ranking)

        expected = [
            "Final Ranking:",
            "1. (tie) Option A, Option C",
            "2. Option B",
            "3. Option D",
        ]
        assert result == expected

    def test_format_ranking_multiple_ties(self):
        """Test formatting a ranking with multiple ties."""
        options = ["Option A", "Option B", "Option C", "Option D"]
        ranking = [[1, 3], [2, 4]]
        result = format_ranking_display(options, ranking)

        expected = [
            "Final Ranking:",
            "1. (tie) Option A, Option C",
            "2. (tie) Option B, Option D",
        ]
        assert result == expected

    def test_format_ranking_all_tied(self):
        """Test formatting a ranking where all options are tied."""
        options = ["Option A", "Option B", "Option C", "Option D"]
        ranking = [[1, 2, 3, 4]]
        result = format_ranking_display(options, ranking)

        expected = ["Final Ranking:", "1. (tie) Option A, Option B, Option C, Option D"]
        assert result == expected

    def test_format_ranking_single_option(self):
        """Test formatting a ranking with a single option."""
        options = ["Option A"]
        ranking = [[1]]
        result = format_ranking_display(options, ranking)

        expected = ["Final Ranking:", "1. Option A"]
        assert result == expected

    def test_format_ranking_empty_options(self):
        """Test formatting a ranking with empty options list."""
        options = []
        ranking = []
        result = format_ranking_display(options, ranking)

        expected = ["Final Ranking:"]
        assert result == expected
