"""
Stock data collector using yfinance.
Fetches OHLCV data, current prices, and basic stock information.
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
import time

from ..config import TICKERS


class StockDataCollector:
    """
    Collects stock market data using yfinance.
    """

    def __init__(self):
        """Initialize the stock data collector."""
        self.cache = {}  # Simple in-memory cache for current prices
        self.cache_timestamp = None
        self.cache_ttl_minutes = 15  # Cache current prices for 15 minutes

    def collect_stock_data(
        self, tickers: List[str], period: str = "3mo"
    ) -> Dict[str, pd.DataFrame]:
        """
        Collect OHLCV data for specified tickers.

        Args:
            tickers: List of stock tickers to fetch data for
            period: Period for historical data ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')

        Returns:
            Dict[str, pd.DataFrame]: Dictionary mapping ticker to DataFrame with OHLCV data
        """
        stock_data = {}

        print(f"📈 Fetching stock data for {tickers} (period: {period})")

        for ticker in tickers:
            try:
                print(f"  Fetching data for {ticker}...")

                # Create yfinance Ticker object
                stock = yf.Ticker(ticker)

                # Fetch historical data
                hist_data = stock.history(period=period)

                if hist_data.empty:
                    print(f"  ⚠️ No data found for {ticker}")
                    continue

                # Clean up the data
                hist_data = hist_data.dropna()

                # Ensure we have the required columns
                required_columns = ["Open", "High", "Low", "Close", "Volume"]
                if not all(col in hist_data.columns for col in required_columns):
                    print(f"  ⚠️ Missing required columns for {ticker}")
                    continue

                # Add ticker column for identification
                hist_data["Ticker"] = ticker

                stock_data[ticker] = hist_data
                print(f"  ✅ Collected {len(hist_data)} days of data for {ticker}")

                # Small delay to avoid overwhelming the API
                time.sleep(0.1)

            except Exception as e:
                print(f"  ❌ Error fetching data for {ticker}: {e}")
                continue

        return stock_data

    def get_current_price(self, ticker: str) -> Optional[float]:
        """
        Get the current (or most recent) price for a ticker.
        Uses caching to avoid excessive API calls.

        Args:
            ticker: Stock ticker symbol

        Returns:
            float or None: Current price, or None if unavailable
        """
        # Check cache first
        if self._is_cache_valid() and ticker in self.cache:
            return self.cache[ticker]

        try:
            stock = yf.Ticker(ticker)

            # Try to get real-time data first
            info = stock.info
            current_price = info.get("currentPrice") or info.get("regularMarketPrice")

            if current_price is None:
                # Fallback to most recent close price
                hist = stock.history(period="1d")
                if not hist.empty:
                    current_price = hist["Close"].iloc[-1]

            if current_price is not None:
                # Update cache
                if not self._is_cache_valid():
                    self.cache = {}
                    self.cache_timestamp = datetime.now()

                self.cache[ticker] = float(current_price)
                return float(current_price)

        except Exception as e:
            print(f"❌ Error getting current price for {ticker}: {e}")

        return None

    def get_current_prices(self, tickers: List[str]) -> Dict[str, float]:
        """
        Get current prices for multiple tickers.

        Args:
            tickers: List of stock ticker symbols

        Returns:
            Dict[str, float]: Mapping of ticker to current price
        """
        prices = {}

        print(f"💰 Getting current prices for {tickers}")

        for ticker in tickers:
            price = self.get_current_price(ticker)
            if price is not None:
                prices[ticker] = price
                print(f"  {ticker}: ${price:.2f}")
            else:
                print(f"  ❌ Could not get price for {ticker}")

        return prices

    def get_stock_info(self, ticker: str) -> Dict:
        """
        Get basic stock information (market cap, sector, etc.).

        Args:
            ticker: Stock ticker symbol

        Returns:
            Dict: Stock information from yfinance
        """
        try:
            stock = yf.Ticker(ticker)
            info = stock.info

            # Extract key information
            stock_info = {
                "symbol": info.get("symbol", ticker),
                "shortName": info.get("shortName", "N/A"),
                "longName": info.get("longName", "N/A"),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "marketCap": info.get("marketCap", 0),
                "floatShares": info.get("floatShares", 0),
                "sharesOutstanding": info.get("sharesOutstanding", 0),
                "bookValue": info.get("bookValue", 0),
                "priceToBook": info.get("priceToBook", 0),
                "earningsQuarterlyGrowth": info.get("earningsQuarterlyGrowth", 0),
                "pegRatio": info.get("pegRatio", 0),
                "forwardPE": info.get("forwardPE", 0),
                "beta": info.get("beta", 0),
                "52WeekHigh": info.get("fiftyTwoWeekHigh", 0),
                "52WeekLow": info.get("fiftyTwoWeekLow", 0),
                "averageVolume": info.get("averageVolume", 0),
                "averageVolume10days": info.get("averageVolume10days", 0),
            }

            return stock_info

        except Exception as e:
            print(f"❌ Error getting stock info for {ticker}: {e}")
            return {}

    def get_multiple_stock_info(self, tickers: List[str]) -> Dict[str, Dict]:
        """
        Get stock information for multiple tickers.

        Args:
            tickers: List of stock ticker symbols

        Returns:
            Dict[str, Dict]: Mapping of ticker to stock information
        """
        stock_infos = {}

        print(f"ℹ️ Getting stock info for {tickers}")

        for ticker in tickers:
            info = self.get_stock_info(ticker)
            if info:
                stock_infos[ticker] = info
                print(f"  ✅ Got info for {ticker}: {info.get('longName', 'N/A')}")
            else:
                print(f"  ❌ Could not get info for {ticker}")

            # Small delay to avoid overwhelming the API
            time.sleep(0.1)

        return stock_infos

    def calculate_returns(self, price_data: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate various return metrics for price data.

        Args:
            price_data: DataFrame with OHLCV data

        Returns:
            pd.DataFrame: DataFrame with additional return columns
        """
        df = price_data.copy()

        # Daily returns
        df["Daily_Return"] = df["Close"].pct_change()

        # Cumulative returns
        df["Cumulative_Return"] = (1 + df["Daily_Return"]).cumprod() - 1

        # Rolling returns (5, 10, 20 days)
        df["Return_5d"] = df["Close"].pct_change(periods=5)
        df["Return_10d"] = df["Close"].pct_change(periods=10)
        df["Return_20d"] = df["Close"].pct_change(periods=20)

        # Volatility (20-day rolling standard deviation of daily returns)
        df["Volatility_20d"] = df["Daily_Return"].rolling(window=20).std() * (
            252**0.5
        )  # Annualized

        return df

    def _is_cache_valid(self) -> bool:
        """
        Check if the current price cache is still valid.

        Returns:
            bool: True if cache is valid, False otherwise
        """
        if self.cache_timestamp is None:
            return False

        time_elapsed = datetime.now() - self.cache_timestamp
        return time_elapsed.total_seconds() < (self.cache_ttl_minutes * 60)


# Convenience functions
def collect_stock_data(
    tickers: List[str] = None, period: str = "3mo"
) -> Dict[str, pd.DataFrame]:
    """
    Convenience function to collect stock data.

    Args:
        tickers: List of tickers (defaults to config TICKERS)
        period: Data period

    Returns:
        Dict[str, pd.DataFrame]: Stock data for each ticker
    """
    if tickers is None:
        tickers = TICKERS

    collector = StockDataCollector()
    return collector.collect_stock_data(tickers, period)


def get_current_prices(tickers: List[str] = None) -> Dict[str, float]:
    """
    Convenience function to get current prices.

    Args:
        tickers: List of tickers (defaults to config TICKERS)

    Returns:
        Dict[str, float]: Current prices for each ticker
    """
    if tickers is None:
        tickers = TICKERS

    collector = StockDataCollector()
    return collector.get_current_prices(tickers)
