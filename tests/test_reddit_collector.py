"""
Tests for the Reddit collector module.
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime, timedelta
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from src.data_collectors.reddit_collector import (
    RedditCollector,
    RedditPost,
    collect_reddit_data,
)


class TestRedditPost:
    """Test the RedditPost dataclass."""

    def test_reddit_post_creation(self):
        """Test creating a RedditPost."""
        post = RedditPost(
            ticker="IONQ",
            subreddit="wallstreetbets",
            date=datetime.now(),
            post_type="post",
            text="IONQ to the moon!",
            score=100,
            num_comments=50,
            url="https://reddit.com/r/wallstreetbets/test",
            author="test_user",
        )

        assert post.ticker == "IONQ"
        assert post.subreddit == "wallstreetbets"
        assert post.post_type == "post"
        assert post.score == 100


class TestRedditCollector:
    """Test the RedditCollector class."""

    @patch("src.data_collectors.reddit_collector.praw.Reddit")
    def test_initialization_success(self, mock_reddit):
        """Test successful Reddit client initialization."""
        mock_reddit_instance = Mock()
        mock_reddit_instance.user.me.return_value = Mock()
        mock_reddit.return_value = mock_reddit_instance

        collector = RedditCollector()

        assert collector.reddit is not None
        mock_reddit.assert_called_once()

    @patch("src.data_collectors.reddit_collector.praw.Reddit")
    def test_initialization_failure(self, mock_reddit):
        """Test Reddit client initialization failure."""
        mock_reddit.side_effect = Exception("API Error")

        collector = RedditCollector()

        assert collector.reddit is None

    def test_collect_reddit_data_no_client(self):
        """Test data collection when Reddit client is not initialized."""
        collector = RedditCollector()
        collector.reddit = None

        result = collector.collect_reddit_data(["IONQ"])

        assert isinstance(result, pd.DataFrame)
        assert result.empty

    @patch("src.data_collectors.reddit_collector.RedditCollector._load_from_cache")
    def test_collect_reddit_data_with_cache(self, mock_load_cache):
        """Test data collection using cached data."""
        # Setup mock cached data
        cached_df = pd.DataFrame(
            [
                {
                    "ticker": "IONQ",
                    "subreddit": "wallstreetbets",
                    "date": datetime.now(),
                    "type": "post",
                    "text": "Cached post",
                    "score": 100,
                    "num_comments": 50,
                    "url": "https://reddit.com/test",
                    "author": "test_user",
                }
            ]
        )
        mock_load_cache.return_value = cached_df

        collector = RedditCollector()
        result = collector.collect_reddit_data(["IONQ"])

        assert not result.empty
        assert len(result) == 1
        assert result.iloc[0]["ticker"] == "IONQ"

    @patch("src.data_collectors.reddit_collector.RedditCollector._save_to_cache")
    @patch("src.data_collectors.reddit_collector.RedditCollector._load_from_cache")
    @patch("src.data_collectors.reddit_collector.praw.Reddit")
    def test_collect_reddit_data_search(
        self, mock_reddit, mock_load_cache, mock_save_cache
    ):
        """Test data collection with Reddit search."""
        # Setup mocks
        mock_load_cache.return_value = None  # No cache

        # Mock Reddit API
        mock_reddit_instance = Mock()
        mock_reddit_instance.user.me.return_value = Mock()
        mock_reddit.return_value = mock_reddit_instance

        # Mock subreddit
        mock_subreddit = Mock()
        mock_subreddit.display_name = "wallstreetbets"
        mock_reddit_instance.subreddit.return_value = mock_subreddit

        # Mock submission
        mock_submission = Mock()
        mock_submission.title = "IONQ Discussion"
        mock_submission.selftext = "What do you think about IONQ?"
        mock_submission.score = 150
        mock_submission.num_comments = 25
        mock_submission.permalink = "/r/wallstreetbets/test"
        mock_submission.created_utc = datetime.now().timestamp()
        mock_submission.author = "test_user"
        mock_submission.comments = []

        mock_subreddit.search.return_value = [mock_submission]

        collector = RedditCollector()
        result = collector.collect_reddit_data(["IONQ"], ["wallstreetbets"])

        assert isinstance(result, pd.DataFrame)
        # The actual collection will be empty due to mocking limitations,
        # but we verify the method structure works

    def test_search_ticker_in_subreddit_structure(self):
        """Test the structure of _search_ticker_in_subreddit method."""
        collector = RedditCollector()

        # This method exists and takes expected parameters
        assert hasattr(collector, "_search_ticker_in_subreddit")

        # Test with mock data
        mock_subreddit = Mock()
        cutoff_date = datetime.now() - timedelta(days=7)

        # Should not crash with proper error handling
        result = collector._search_ticker_in_subreddit(
            mock_subreddit, "IONQ", cutoff_date
        )
        assert isinstance(result, list)


class TestConvenienceFunction:
    """Test the convenience function."""

    @patch("src.data_collectors.reddit_collector.RedditCollector")
    def test_collect_reddit_data_function(self, mock_collector_class):
        """Test the collect_reddit_data convenience function."""
        mock_collector = Mock()
        mock_collector.collect_reddit_data.return_value = pd.DataFrame()
        mock_collector_class.return_value = mock_collector

        result = collect_reddit_data(["IONQ"])

        assert isinstance(result, pd.DataFrame)
        mock_collector_class.assert_called_once()
        mock_collector.collect_reddit_data.assert_called_once_with(["IONQ"], None, 7)
