"""
Configuration and constants for the Quantum Stock Bubble Alert System.
"""

import os
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Stock tickers to monitor
TICKERS: List[str] = ["IONQ", "RGTI", "QUBT", "OKLO"]

# Reddit configuration
SUBREDDITS: List[str] = ["wallstreetbets", "stocks", "investing", "options"]
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = "i_hate_quantum_v1"

# Alert thresholds
SENTIMENT_EUPHORIA_THRESHOLD: float = 0.25  # Sentiment above this = euphoria
MENTION_SPIKE_MULTIPLIER: float = 3.0  # Alert if mentions > 3x baseline
MIN_PUT_SCORE: int = 70  # Only alert if combined score >= 70

# Scan frequency
SCAN_INTERVAL_HOURS: int = int(
    os.getenv("SCAN_INTERVAL_HOURS", "4")
)  # Run every 4 hours

# Technical analysis parameters
RSI_PERIOD: int = 14
RSI_OVERBOUGHT: int = 70
VOLUME_LOOKBACK_DAYS: int = 20

# Options analysis parameters
UNUSUAL_VOLUME_MULTIPLIER: float = 5.0  # Volume > 5x average = unusual
PUT_CALL_RATIO_THRESHOLD: float = 1.5  # P/C ratio > 1.5 = elevated

# Sentiment analysis parameters
SENTIMENT_LOOKBACK_DAYS: int = 7  # How far back to look for Reddit data
BASELINE_LOOKBACK_DAYS: int = 30  # Historical baseline for mention counts

# Data caching
CACHE_TTL_HOURS: int = 1  # Cache Reddit data for 1 hour
RATE_LIMIT_DELAY: float = 2.0  # Seconds between Reddit API calls

# Scoring weights
SENTIMENT_WEIGHT: float = 0.3
TECHNICAL_WEIGHT: float = 0.4
OPTIONS_WEIGHT: float = 0.3

# Email configuration (optional)
# SMTP_HOST = os.getenv('SMTP_HOST')
# SMTP_PORT = int(os.getenv('SMTP_PORT', '587'))
# SMTP_USER = os.getenv('SMTP_USER')
# SMTP_PASSWORD = os.getenv('SMTP_PASSWORD')
# ALERT_EMAIL = os.getenv('ALERT_EMAIL')

# File paths
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
CACHE_DIR = os.path.join(DATA_DIR, "cache")
LOGS_DIR = os.path.join(DATA_DIR, "logs")

# Create directories if they don't exist
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)


def validate_config() -> bool:
    """
    Validate that all required configuration is present.

    Returns:
        bool: True if configuration is valid, False otherwise
    """
    required_configs = [
        (REDDIT_CLIENT_ID, "REDDIT_CLIENT_ID"),
        (REDDIT_CLIENT_SECRET, "REDDIT_CLIENT_SECRET"),
    ]

    missing_configs = []
    for config_value, config_name in required_configs:
        if not config_value:
            missing_configs.append(config_name)

    if missing_configs:
        print(f"❌ Missing required configuration: {', '.join(missing_configs)}")
        print("Please check your .env file and ensure all required variables are set.")
        return False

    return True


def get_cache_file_path(identifier: str) -> str:
    """
    Get the cache file path for a given identifier.

    Args:
        identifier: Unique identifier for the cache file

    Returns:
        str: Full path to the cache file
    """
    return os.path.join(CACHE_DIR, f"{identifier}.json")


def get_log_file_path(timestamp_str: str) -> str:
    """
    Get the log file path for a given timestamp.

    Args:
        timestamp_str: Timestamp string for the log file

    Returns:
        str: Full path to the log file
    """
    return os.path.join(LOGS_DIR, f"{timestamp_str}.json")
