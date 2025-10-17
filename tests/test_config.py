"""
Tests for the config module.
"""

import pytest
import os
from unittest.mock import patch, MagicMock

# Add src to path for imports
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from src.config import (
    TICKERS,
    SUBREDDITS,
    validate_config,
    get_cache_file_path,
    get_log_file_path,
    SENTIMENT_EUPHORIA_THRESHOLD,
    MIN_PUT_SCORE,
)


class TestConfig:
    """Test configuration module."""

    def test_default_values(self):
        """Test that default configuration values are reasonable."""
        assert isinstance(TICKERS, list)
        assert len(TICKERS) > 0
        assert "IONQ" in TICKERS
        assert "RGTI" in TICKERS
        assert "QUBT" in TICKERS
        assert "OKLO" in TICKERS

        assert isinstance(SUBREDDITS, list)
        assert len(SUBREDDITS) > 0
        assert "wallstreetbets" in SUBREDDITS

        assert isinstance(SENTIMENT_EUPHORIA_THRESHOLD, float)
        assert 0 < SENTIMENT_EUPHORIA_THRESHOLD < 1

        assert isinstance(MIN_PUT_SCORE, int)
        assert 0 < MIN_PUT_SCORE <= 100

    @patch.dict(
        os.environ,
        {
            "REDDIT_CLIENT_ID": "test_client_id",
            "REDDIT_CLIENT_SECRET": "test_client_secret",
        },
    )
    def test_validate_config_with_credentials(self):
        """Test config validation when credentials are provided."""
        # Reload config to pick up environment variables
        import importlib
        import src.config

        importlib.reload(src.config)

        result = src.config.validate_config()
        assert result is True

    @patch.dict(os.environ, {}, clear=True)
    def test_validate_config_without_credentials(self):
        """Test config validation when credentials are missing."""
        # Reload config to clear environment variables
        import importlib
        import src.config

        importlib.reload(src.config)

        result = src.config.validate_config()
        assert result is False

    def test_cache_file_path(self):
        """Test cache file path generation."""
        identifier = "test_cache"
        path = get_cache_file_path(identifier)

        assert isinstance(path, str)
        assert identifier in path
        assert path.endswith(".json")

    def test_log_file_path(self):
        """Test log file path generation."""
        timestamp = "2025-01-01_12-00"
        path = get_log_file_path(timestamp)

        assert isinstance(path, str)
        assert timestamp in path
        assert path.endswith(".json")
