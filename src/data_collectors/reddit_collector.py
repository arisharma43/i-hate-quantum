"""
Reddit data collector using PRAW (Python Reddit API Wrapper).
Collects stock mentions from specified subreddits.
"""

import praw
import pandas as pd
import time
import json
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict

from ..config import (
    REDDIT_CLIENT_ID,
    REDDIT_CLIENT_SECRET,
    REDDIT_USER_AGENT,
    SUBREDDITS,
    SENTIMENT_LOOKBACK_DAYS,
    RATE_LIMIT_DELAY,
    CACHE_TTL_HOURS,
    get_cache_file_path,
)


@dataclass
class RedditPost:
    """Data class to represent a Reddit post or comment."""

    ticker: str
    subreddit: str
    date: datetime
    post_type: str  # 'post' or 'comment'
    text: str
    score: int
    num_comments: int
    url: str
    author: str


class RedditCollector:
    """
    Collects Reddit data for stock mentions using PRAW.
    """

    def __init__(self):
        """Initialize Reddit API client."""
        self.reddit = None
        self._initialize_reddit_client()

    def _initialize_reddit_client(self) -> None:
        """
        Initialize the Reddit API client with credentials.
        """
        try:
            self.reddit = praw.Reddit(
                client_id=REDDIT_CLIENT_ID,
                client_secret=REDDIT_CLIENT_SECRET,
                user_agent=REDDIT_USER_AGENT,
            )
            # Test the connection
            _ = self.reddit.user.me()
            print("✅ Reddit API client initialized successfully")
        except Exception as e:
            print(f"❌ Failed to initialize Reddit API client: {e}")
            print("Please check your Reddit API credentials in the .env file")
            self.reddit = None

    def collect_reddit_data(
        self,
        tickers: List[str],
        subreddits: List[str] = None,
        days_back: int = SENTIMENT_LOOKBACK_DAYS,
        use_cache: bool = True,
    ) -> pd.DataFrame:
        """
        Collect Reddit data for specified tickers from specified subreddits.

        Args:
            tickers: List of stock tickers to search for
            subreddits: List of subreddit names to search (defaults to config)
            days_back: How many days back to search
            use_cache: Whether to use cached data if available

        Returns:
            pd.DataFrame: DataFrame with columns [ticker, subreddit, date, type, text, score, num_comments, url, author]
        """
        if not self.reddit:
            print("❌ Reddit API client not initialized")
            return pd.DataFrame()

        if subreddits is None:
            subreddits = SUBREDDITS

        # Check cache first
        if use_cache:
            cache_key = (
                f"reddit_data_{'-'.join(tickers)}_{'-'.join(subreddits)}_{days_back}"
            )
            cached_data = self._load_from_cache(cache_key)
            if cached_data is not None:
                print(f"✅ Loaded Reddit data from cache ({len(cached_data)} rows)")
                return cached_data

        all_posts = []
        cutoff_date = datetime.now() - timedelta(days=days_back)

        print(f"🔍 Collecting Reddit data for {tickers} from {subreddits}")

        for subreddit_name in subreddits:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                print(f"  Searching r/{subreddit_name}...")

                # Search for each ticker in the subreddit
                for ticker in tickers:
                    posts_found = self._search_ticker_in_subreddit(
                        subreddit, ticker, cutoff_date
                    )
                    all_posts.extend(posts_found)

                    # Rate limiting
                    time.sleep(RATE_LIMIT_DELAY)

            except Exception as e:
                print(f"❌ Error searching r/{subreddit_name}: {e}")
                continue

        # Convert to DataFrame
        if all_posts:
            df = pd.DataFrame([asdict(post) for post in all_posts])
            print(f"✅ Collected {len(df)} Reddit posts/comments")

            # Cache the results
            if use_cache:
                self._save_to_cache(cache_key, df)

            return df
        else:
            print("⚠️ No Reddit data found")
            return pd.DataFrame()

    def _search_ticker_in_subreddit(
        self, subreddit, ticker: str, cutoff_date: datetime
    ) -> List[RedditPost]:
        """
        Search for a specific ticker in a subreddit.

        Args:
            subreddit: PRAW subreddit object
            ticker: Stock ticker to search for
            cutoff_date: Don't include posts older than this

        Returns:
            List[RedditPost]: List of posts and comments containing the ticker
        """
        posts = []

        try:
            # Search recent posts
            search_results = subreddit.search(
                ticker, sort="new", time_filter="week", limit=100
            )

            for submission in search_results:
                post_date = datetime.fromtimestamp(submission.created_utc)

                if post_date < cutoff_date:
                    continue

                # Check if ticker is actually mentioned (case insensitive)
                if (
                    ticker.upper() in submission.title.upper()
                    or ticker.upper() in submission.selftext.upper()
                ):
                    # Add the main post
                    posts.append(
                        RedditPost(
                            ticker=ticker,
                            subreddit=subreddit.display_name,
                            date=post_date,
                            post_type="post",
                            text=f"{submission.title} {submission.selftext}".strip(),
                            score=submission.score,
                            num_comments=submission.num_comments,
                            url=f"https://reddit.com{submission.permalink}",
                            author=(
                                str(submission.author)
                                if submission.author
                                else "[deleted]"
                            ),
                        )
                    )

                    # Add top comments
                    try:
                        submission.comments.replace_more(limit=0)
                        for comment in submission.comments[:5]:  # Top 5 comments
                            if (
                                hasattr(comment, "body")
                                and ticker.upper() in comment.body.upper()
                            ):
                                comment_date = datetime.fromtimestamp(
                                    comment.created_utc
                                )
                                if comment_date >= cutoff_date:
                                    posts.append(
                                        RedditPost(
                                            ticker=ticker,
                                            subreddit=subreddit.display_name,
                                            date=comment_date,
                                            post_type="comment",
                                            text=comment.body,
                                            score=comment.score,
                                            num_comments=0,  # Comments don't have nested comments in our model
                                            url=f"https://reddit.com{comment.permalink}",
                                            author=(
                                                str(comment.author)
                                                if comment.author
                                                else "[deleted]"
                                            ),
                                        )
                                    )
                    except Exception as e:
                        print(f"  ⚠️ Could not load comments for post: {e}")
                        continue

        except Exception as e:
            print(f"❌ Error searching for {ticker} in r/{subreddit.display_name}: {e}")

        return posts

    def _load_from_cache(self, cache_key: str) -> Optional[pd.DataFrame]:
        """
        Load data from cache if it exists and is fresh.

        Args:
            cache_key: Unique identifier for the cached data

        Returns:
            pd.DataFrame or None: Cached data if available and fresh
        """
        cache_file = get_cache_file_path(cache_key)

        if not os.path.exists(cache_file):
            return None

        try:
            # Check if cache is fresh
            file_age = datetime.now() - datetime.fromtimestamp(
                os.path.getmtime(cache_file)
            )
            if file_age > timedelta(hours=CACHE_TTL_HOURS):
                print(f"  Cache expired for {cache_key}")
                return None

            # Load cached data
            with open(cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            df = pd.DataFrame(data)
            if not df.empty:
                df["date"] = pd.to_datetime(df["date"])

            return df

        except Exception as e:
            print(f"  ⚠️ Error loading cache for {cache_key}: {e}")
            return None

    def _save_to_cache(self, cache_key: str, df: pd.DataFrame) -> None:
        """
        Save data to cache.

        Args:
            cache_key: Unique identifier for the cached data
            df: DataFrame to cache
        """
        try:
            cache_file = get_cache_file_path(cache_key)

            # Convert DataFrame to JSON-serializable format
            data = df.copy()
            # Convert datetime to string format for JSON serialization
            if "date" in data.columns and not data.empty:
                data["date"] = data["date"].apply(
                    lambda x: x.isoformat() if hasattr(x, "isoformat") else str(x)
                )

            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(data.to_dict("records"), f, ensure_ascii=False, indent=2)

            print(f"  💾 Cached Reddit data to {cache_file}")

        except Exception as e:
            print(f"  ⚠️ Error saving cache for {cache_key}: {e}")


def collect_reddit_data(
    tickers: List[str],
    subreddits: List[str] = None,
    days_back: int = SENTIMENT_LOOKBACK_DAYS,
) -> pd.DataFrame:
    """
    Convenience function to collect Reddit data.

    Args:
        tickers: List of stock tickers to search for
        subreddits: List of subreddit names to search (defaults to config)
        days_back: How many days back to search

    Returns:
        pd.DataFrame: DataFrame with Reddit posts and comments
    """
    collector = RedditCollector()
    return collector.collect_reddit_data(tickers, subreddits, days_back)
