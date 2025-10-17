"""
Tests for the stock data collector module.
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import os
import sys

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from src.data_collectors.stock_data_collector import (
    StockDataCollector,
    collect_stock_data,
    get_current_prices,
)


class TestStockDataCollector:
    """Test the StockDataCollector class."""

    def test_initialization(self):
        """Test collector initialization."""
        collector = StockDataCollector()

        assert collector.cache == {}
        assert collector.cache_timestamp is None
        assert collector.cache_ttl_minutes == 15

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_collect_stock_data_success(self, mock_ticker):
        """Test successful stock data collection."""
        # Mock yfinance data
        mock_stock = Mock()
        mock_history = pd.DataFrame(
            {
                "Open": [100.0, 101.0, 102.0],
                "High": [105.0, 106.0, 107.0],
                "Low": [99.0, 100.0, 101.0],
                "Close": [104.0, 105.0, 106.0],
                "Volume": [1000000, 1100000, 1200000],
            },
            index=pd.date_range("2025-01-01", periods=3),
        )

        mock_stock.history.return_value = mock_history
        mock_ticker.return_value = mock_stock

        collector = StockDataCollector()
        result = collector.collect_stock_data(["TEST"])

        assert isinstance(result, dict)
        assert "TEST" in result
        assert isinstance(result["TEST"], pd.DataFrame)
        assert len(result["TEST"]) == 3
        assert "Ticker" in result["TEST"].columns
        assert result["TEST"]["Ticker"].iloc[0] == "TEST"

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_collect_stock_data_empty_response(self, mock_ticker):
        """Test handling of empty data response."""
        mock_stock = Mock()
        mock_stock.history.return_value = pd.DataFrame()  # Empty DataFrame
        mock_ticker.return_value = mock_stock

        collector = StockDataCollector()
        result = collector.collect_stock_data(["TEST"])

        assert isinstance(result, dict)
        assert "TEST" not in result  # Should not include tickers with empty data

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_collect_stock_data_exception(self, mock_ticker):
        """Test handling of exceptions during data collection."""
        mock_ticker.side_effect = Exception("API Error")

        collector = StockDataCollector()
        result = collector.collect_stock_data(["TEST"])

        assert isinstance(result, dict)
        assert len(result) == 0  # Should return empty dict on error

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_get_current_price_from_info(self, mock_ticker):
        """Test getting current price from stock info."""
        mock_stock = Mock()
        mock_stock.info = {"currentPrice": 150.50}
        mock_ticker.return_value = mock_stock

        collector = StockDataCollector()
        price = collector.get_current_price("TEST")

        assert price == 150.50
        assert "TEST" in collector.cache
        assert collector.cache["TEST"] == 150.50

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_get_current_price_from_history(self, mock_ticker):
        """Test getting current price from historical data fallback."""
        mock_stock = Mock()
        mock_stock.info = {}  # No current price in info
        mock_history = pd.DataFrame({"Close": [145.25]}, index=[datetime.now()])
        mock_stock.history.return_value = mock_history
        mock_ticker.return_value = mock_stock

        collector = StockDataCollector()
        price = collector.get_current_price("TEST")

        assert price == 145.25

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_get_current_price_cache_hit(self, mock_ticker):
        """Test cache hit when getting current price."""
        # Pre-populate cache
        collector = StockDataCollector()
        collector.cache = {"TEST": 123.45}
        collector.cache_timestamp = datetime.now()

        price = collector.get_current_price("TEST")

        assert price == 123.45
        # Should not call yfinance API due to cache hit
        mock_ticker.assert_not_called()

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_get_current_prices_multiple(self, mock_ticker):
        """Test getting current prices for multiple tickers."""
        mock_stock = Mock()

        # Return different prices based on ticker
        def mock_info_side_effect(*args):
            ticker_instance = args[0] if args else mock_ticker.return_value
            if hasattr(ticker_instance, "_ticker_symbol"):
                if ticker_instance._ticker_symbol == "IONQ":
                    return Mock(info={"currentPrice": 10.50})
                elif ticker_instance._ticker_symbol == "RGTI":
                    return Mock(info={"currentPrice": 25.75})
            return Mock(info={"currentPrice": 100.00})

        mock_ticker.side_effect = lambda x: Mock(info={"currentPrice": 50.00})

        collector = StockDataCollector()
        prices = collector.get_current_prices(["TEST1", "TEST2"])

        assert isinstance(prices, dict)
        # Should attempt to get prices for both tickers
        assert len(mock_ticker.call_args_list) == 2

    @patch("src.data_collectors.stock_data_collector.yf.Ticker")
    def test_get_stock_info(self, mock_ticker):
        """Test getting stock information."""
        mock_stock = Mock()
        mock_stock.info = {
            "symbol": "TEST",
            "shortName": "Test Corp",
            "longName": "Test Corporation Inc.",
            "sector": "Technology",
            "industry": "Software",
            "marketCap": 1000000000,
            "floatShares": 50000000,
            "beta": 1.2,
            "fiftyTwoWeekHigh": 200.0,
            "fiftyTwoWeekLow": 50.0,
        }
        mock_ticker.return_value = mock_stock

        collector = StockDataCollector()
        info = collector.get_stock_info("TEST")

        assert isinstance(info, dict)
        assert info["symbol"] == "TEST"
        assert info["shortName"] == "Test Corp"
        assert info["sector"] == "Technology"
        assert info["marketCap"] == 1000000000

    def test_calculate_returns(self):
        """Test return calculations."""
        # Create sample price data
        price_data = pd.DataFrame(
            {
                "Open": [100, 101, 102, 103, 104],
                "High": [105, 106, 107, 108, 109],
                "Low": [99, 100, 101, 102, 103],
                "Close": [104, 105, 106, 107, 108],
                "Volume": [1000000] * 5,
            },
            index=pd.date_range("2025-01-01", periods=5),
        )

        collector = StockDataCollector()
        result = collector.calculate_returns(price_data)

        assert "Daily_Return" in result.columns
        assert "Cumulative_Return" in result.columns
        assert "Return_5d" in result.columns
        assert "Volatility_20d" in result.columns

        # Check that daily return calculation is correct
        expected_return_day2 = (105 - 104) / 104
        assert abs(result["Daily_Return"].iloc[1] - expected_return_day2) < 1e-10

    def test_cache_validation(self):
        """Test cache validity checking."""
        collector = StockDataCollector()

        # No cache timestamp
        assert not collector._is_cache_valid()

        # Recent timestamp
        collector.cache_timestamp = datetime.now()
        assert collector._is_cache_valid()

        # Old timestamp
        collector.cache_timestamp = datetime.now() - pd.Timedelta(hours=1)
        assert not collector._is_cache_valid()


class TestConvenienceFunctions:
    """Test the convenience functions."""

    @patch("src.data_collectors.stock_data_collector.StockDataCollector")
    def test_collect_stock_data_function(self, mock_collector_class):
        """Test the collect_stock_data convenience function."""
        mock_collector = Mock()
        mock_collector.collect_stock_data.return_value = {}
        mock_collector_class.return_value = mock_collector

        result = collect_stock_data(["TEST"])

        assert isinstance(result, dict)
        mock_collector_class.assert_called_once()
        mock_collector.collect_stock_data.assert_called_once_with(["TEST"], "3mo")

    @patch("src.data_collectors.stock_data_collector.StockDataCollector")
    def test_get_current_prices_function(self, mock_collector_class):
        """Test the get_current_prices convenience function."""
        mock_collector = Mock()
        mock_collector.get_current_prices.return_value = {}
        mock_collector_class.return_value = mock_collector

        result = get_current_prices(["TEST"])

        assert isinstance(result, dict)
        mock_collector_class.assert_called_once()
        mock_collector.get_current_prices.assert_called_once_with(["TEST"])
