# Quantum Stock Bubble Alert System 📈💥

Automated monitoring system to detect when quantum computing and nuclear energy stocks (IONQ, RGTI, QUBT, OKLO) reach bubble peaks using sentiment analysis, technical analysis, and options flow data to generate high-confidence PUT entry signals.

## 🚀 Quick Start

### Week 1 - Core Data Collection (✅ COMPLETED)

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Up Reddit API Credentials**
   ```bash
   # Copy the example environment file
   copy .env.example .env
   
   # Edit .env with your Reddit API credentials
   # Get credentials at: https://www.reddit.com/prefs/apps
   ```

3. **Test Core Components**
   ```bash
   python test_week1.py
   ```

### Week 2 - Analysis Logic (📋 TODO)
- sentiment_analyzer.py
- technical_analyzer.py

### Week 3 - Options & Scoring (📋 TODO)
- options_collector.py
- options_analyzer.py
- signal_scorer.py

### Week 4 - Integration (📋 TODO)
- alert_manager.py
- main.py orchestrator
- End-to-end testing

## 📁 Project Structure

```
quantum-bubble-detector/
├── src/
│   ├── config.py                 # ✅ Configuration and constants
│   ├── data_collectors/
│   │   ├── reddit_collector.py   # ✅ Reddit sentiment scraping
│   │   ├── stock_data_collector.py  # ✅ yfinance price/volume data
│   │   └── options_collector.py  # 📋 Options chain data
│   ├── analyzers/
│   │   ├── sentiment_analyzer.py # 📋 Process Reddit data
│   │   ├── technical_analyzer.py # 📋 Calculate TA indicators
│   │   └── options_analyzer.py   # 📋 Detect unusual options activity
│   ├── scoring/
│   │   └── signal_scorer.py      # 📋 Combine all signals into 0-100 score
│   ├── alerts/
│   │   └── alert_manager.py      # 📋 Send notifications (email/console)
│   └── main.py                   # 📋 Main orchestration loop
├── data/
│   ├── cache/                    # ✅ Cached API responses
│   └── logs/                     # ✅ Historical scan results
├── tests/                        # ✅ Unit tests
├── .env.example                  # ✅ Environment variables template
├── requirements.txt              # ✅ Dependencies
└── test_week1.py                # ✅ Week 1 component tester
```

## 🎯 Target Stocks

- **IONQ** - IonQ Inc (Quantum Computing)
- **RGTI** - Rigetti Computing (Quantum Computing)  
- **QUBT** - Quantum Computing Inc
- **OKLO** - Oklo Inc (Nuclear Energy)

## 🔧 Configuration

Key settings in `src/config.py`:
- `SENTIMENT_EUPHORIA_THRESHOLD = 0.25` - Sentiment above this = euphoria
- `MIN_PUT_SCORE = 70` - Only alert if combined score >= 70
- `SCAN_INTERVAL_HOURS = 4` - Run every 4 hours
- `RSI_OVERBOUGHT = 70` - RSI threshold for overbought conditions

## 📊 Alert Example

When a PUT signal is detected (score >= 70), you'll get an alert like:

```
🚨 OKLO PUT SIGNAL - SCORE: 85/100
════════════════════════════════════════════════════════════

SENTIMENT ANALYSIS (Score: 90/100)
  ✅ Reddit mentions: 543 (10.6x baseline of 51)
  ✅ Sentiment: 0.31 (EUPHORIA - threshold: 0.25)
  ✅ WSB front page: 3 posts with >5k upvotes

TECHNICAL ANALYSIS (Score: 82/100)  
  ✅ RSI: 78.3 (OVERBOUGHT - threshold: 70)
  ✅ Price vs 200-day MA: +157% (extremely extended)

OPTIONS FLOW (Score: 75/100)
  ✅ Unusual put volume: 4.8x average
  ✅ Put/Call Ratio: 1.8 (elevated, avg: 0.9)

Current Price: $34.50
Timestamp: 2025-10-17 14:23:45
════════════════════════════════════════════════════════════
```

## � Testing

Run tests for individual components:
```bash
# Test Week 1 components
python test_week1.py

# Run unit tests (when available)
pytest tests/
```

## 📚 Development Progress

✅ **Week 1 Complete** - Core data collection infrastructure
📋 **Week 2** - Sentiment and technical analysis
📋 **Week 3** - Options analysis and scoring
📋 **Week 4** - Alerts and orchestration

## �🤑 Reddit API Setup

1. Go to https://www.reddit.com/prefs/apps
2. Click "Create App" or "Create Another App"
3. Choose "script" type
4. Note down your `client_id` and `client_secret`
5. Add them to your `.env` file

## ⚠️ Disclaimer

Not financial advice. Pls don't sue me
