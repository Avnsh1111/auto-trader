# 🤖 AI-Driven Auto Trading System for Bank Nifty

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A production-ready, AI-powered automated trading system for the Indian stock market, specifically designed for **Bank Nifty** options trading using Zerodha Kite Connect API and OpenAI's ChatGPT.

## ⚠️ **IMPORTANT DISCLAIMER**

**This software is for educational and research purposes only.**

- Trading involves substantial risk of loss
- Past performance does not guarantee future results
- Always test thoroughly in **Paper Trading Mode** before considering live trading
- The authors are not responsible for any financial losses
- Use at your own risk

## ✨ Key Features

### 🎯 Dual Trading Modes
- **Paper Trading**: Simulate trades with no real money at risk
- **Live Trading**: Execute real trades via Zerodha Kite Connect (with extensive safety checks)

### 🧠 AI-Powered Decision Making
- ChatGPT integration for intelligent trading signals
- Technical analysis with multiple indicators (RSI, EMA, VWAP, SuperTrend)
- Structured JSON-based AI responses for reliability
- Confidence scoring and risk level assessment

### 🛡️ Comprehensive Risk Management
- Daily profit/loss limits
- Maximum trades per day
- Per-trade loss limits
- Trailing stop-loss
- No-trade zones (market open/close)
- Emergency stop functionality

### 📊 Bank Nifty Specialization
- Automatic weekly expiry detection
- ATM/ITM/OTM strike selection
- Lot size calculation based on budget
- Margin validation before orders

### 🖥️ Modern Dashboard
- Real-time P&L tracking
- Trade history with detailed analytics
- System health monitoring
- Risk limit progress bars
- One-click trade execution and monitoring

### 🏗️ Production-Ready Architecture
- FastAPI backend with async operations
- PostgreSQL database with SQLAlchemy ORM
- Docker & Docker Compose support
- Comprehensive logging
- Unit tests for critical components
- RESTful API for integration

## 📁 Project Structure

```
auto_trader/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config/
│   │   └── settings.py         # Configuration management
│   ├── core/
│   │   ├── kite_client.py      # Zerodha Kite Connect wrapper
│   │   ├── ai_engine.py        # ChatGPT integration
│   │   ├── strategy.py         # Technical analysis engine
│   │   ├── risk_manager.py     # Risk management system
│   │   └── order_manager.py    # Order execution (paper/live)
│   ├── models/
│   │   ├── user.py             # User model
│   │   ├── trade.py            # Trade model
│   │   ├── daily_stats.py      # Daily statistics
│   │   └── log.py              # Application logs
│   ├── services/
│   │   └── trading_service.py  # Main trading orchestrator
│   ├── api/
│   │   └── routes.py           # API endpoints
│   └── dashboard/
│       └── index.html          # Trading dashboard
├── scripts/
│   ├── start_paper.py          # Paper trading launcher
│   └── start_live.py           # Live trading launcher
├── tests/                      # Unit tests
├── docker/                     # Docker configuration
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 15+ (or use Docker)
- Zerodha Kite Connect API credentials
- OpenAI API key

### 1. Clone the Repository

```bash
git clone <repository-url>
cd slider
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```bash
# Trading Mode
TRADING_MODE=paper
LIVE_TRADING_ENABLED=false

# Zerodha Kite Connect
KITE_API_KEY=your_api_key
KITE_API_SECRET=your_api_secret
KITE_ACCESS_TOKEN=your_access_token

# OpenAI
OPENAI_API_KEY=your_openai_key

# Database
DATABASE_URL=postgresql+asyncpg://trader:password@localhost:5432/auto_trader

# Risk Parameters
MAX_DAILY_PROFIT=5000
MAX_DAILY_LOSS=3000
MAX_TRADES_PER_DAY=10
```

### 5. Setup Database

#### Option A: Using Docker

```bash
docker-compose up -d postgres
```

#### Option B: Manual PostgreSQL Setup

```sql
CREATE DATABASE auto_trader;
CREATE USER trader WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE auto_trader TO trader;
```

### 6. Initialize Database

```bash
# Run the FastAPI app once to create tables
python -m uvicorn app.main:app --reload
```

Visit `http://localhost:8000/api/health` to verify setup.

### 7. Start Trading (Paper Mode)

#### Option A: Using Web Dashboard

```bash
# Start the server
python -m uvicorn app.main:app --reload

# Open browser
open http://localhost:8000
```

Click "Execute Trade" to run trading cycles manually.

#### Option B: Using Automated Script

```bash
python scripts/start_paper.py
```

This will run automated trading cycles on a schedule.

## 🔧 Configuration Guide

### Trading Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `TRADING_SYMBOL` | Symbol to trade | BANKNIFTY |
| `USER_BUDGET` | Budget per trade | 50000 |
| `STRIKE_SELECTION` | Strike selection (ATM/ITM1/ITM2/OTM1/OTM2) | ATM |
| `OPTION_TYPE` | Option type (CE/PE/BOTH) | CE |

### Risk Management

| Parameter | Description | Default |
|-----------|-------------|---------|
| `MAX_DAILY_PROFIT` | Max profit before stopping | 5000 |
| `MAX_DAILY_LOSS` | Max loss before stopping | 3000 |
| `MAX_TRADES_PER_DAY` | Max trades per day | 10 |
| `MAX_LOSS_PER_TRADE` | Max loss per single trade | 1000 |
| `STOP_LOSS_PERCENT` | Stop loss percentage | 5.0 |
| `TARGET_PROFIT_PERCENT` | Target profit percentage | 10.0 |

### AI Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `AI_CONFIDENCE_THRESHOLD` | Minimum confidence to trade | 0.7 |
| `ACCEPTABLE_RISK_LEVELS` | Acceptable risk levels | LOW,MEDIUM |
| `OPENAI_MODEL` | ChatGPT model | gpt-4-turbo-preview |

### Trading Hours

| Parameter | Description | Default |
|-----------|-------------|---------|
| `TRADING_START_TIME` | Trading start time | 09:20 |
| `TRADING_END_TIME` | Trading end time | 15:15 |
| `NO_TRADE_START_TIME` | No-trade start (morning) | 09:15 |
| `NO_TRADE_END_TIME` | No-trade end (morning) | 09:30 |
| `NO_TRADE_EOD_TIME` | No-trade before close | 15:15 |

## 📚 API Documentation

### System Endpoints

#### GET `/api/health`
Health check endpoint.

```json
{
  "status": "healthy",
  "mode": "paper",
  "timestamp": "2024-01-16T10:00:00"
}
```

#### GET `/api/system/status`
Get comprehensive system status.

```json
{
  "mode": "paper",
  "is_trading_stopped": false,
  "trading_time": true,
  "kite_connected": true,
  "daily_stats": {...},
  "limits": {...}
}
```

### Trading Endpoints

#### POST `/api/trading/execute`
Execute one trading cycle.

**Response:**
```json
{
  "success": true,
  "trade_id": 123,
  "signal": {
    "action": "BUY",
    "confidence": 0.85,
    "risk_level": "LOW"
  }
}
```

#### POST `/api/trading/monitor`
Monitor open trades for stop-loss/target.

#### POST `/api/trading/close/{trade_id}`
Manually close a specific trade.

### Data Endpoints

#### GET `/api/trades?limit=50`
Get recent trades.

#### GET `/api/trades/{trade_id}`
Get detailed trade information.

#### GET `/api/stats/today`
Get today's statistics.

#### GET `/api/stats/daily?days=7`
Get daily statistics for multiple days.

### Emergency Control

#### POST `/api/emergency/stop`
Emergency stop - halt all trading immediately.

## 🔐 Security Best Practices

### API Keys Management

1. **Never commit `.env` file** to version control
2. **Use encryption** for storing API keys in database
3. **Rotate keys regularly**
4. **Use environment-specific credentials**

### Live Trading Safety

Before enabling live trading:

1. ✅ Test extensively in paper mode for at least 2 weeks
2. ✅ Verify all risk limits are appropriate
3. ✅ Start with small budget
4. ✅ Monitor actively during initial trades
5. ✅ Have emergency stop readily accessible
6. ✅ Understand all risks involved

### Switching to Live Trading

**⚠️ WARNING: Only proceed if you fully understand the risks**

1. Update `.env`:
```bash
TRADING_MODE=live
LIVE_TRADING_ENABLED=true
```

2. Verify Kite API credentials are correct

3. Test with minimal budget first

4. Use the live trading script:
```bash
python scripts/start_live.py
```

## 🐳 Docker Deployment

### Using Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f trading_app

# Stop services
docker-compose down
```

### Individual Container

```bash
# Build image
docker build -t auto-trader .

# Run container
docker run -d \
  --name trading-app \
  -p 8000:8000 \
  --env-file .env \
  auto-trader
```

## 🧪 Testing

### Run All Tests

```bash
pytest tests/ -v
```

### Run Specific Test

```bash
pytest tests/test_strategy.py -v
```

### With Coverage

```bash
pytest tests/ --cov=app --cov-report=html
```

## 📊 Monitoring & Logs

### Application Logs

Logs are stored in `logs/trading_system.log`

```bash
# View live logs
tail -f logs/trading_system.log

# Filter by level
grep "ERROR" logs/trading_system.log
```

### Database Logs

All trades, daily stats, and system logs are stored in PostgreSQL.

Access via:
- Dashboard: `http://localhost:8000`
- API: `http://localhost:8000/api/logs`
- PgAdmin: `http://localhost:5050` (if using Docker Compose)

## 🎓 How It Works

### Trading Cycle

1. **Risk Check**: Verify daily limits not exceeded
2. **Time Check**: Ensure within trading hours and not in no-trade zone
3. **Instrument Selection**: Get Bank Nifty ATM/ITM/OTM strike for nearest expiry
4. **Market Analysis**: Fetch OHLC data and calculate technical indicators
5. **AI Decision**: Send market context to ChatGPT for trading signal
6. **Signal Validation**: Verify confidence and risk level meet thresholds
7. **Position Sizing**: Calculate quantity based on budget and lot size
8. **Trade Validation**: Final risk checks before execution
9. **Order Execution**: Place order (simulated in paper mode, real in live mode)
10. **Monitoring**: Track open trades for stop-loss and target hits

### AI Decision Process

The system sends structured market data to ChatGPT:

```json
{
  "current_time": "2024-01-16 10:30:00",
  "symbol": "BANKNIFTY",
  "ltp": 45000,
  "rsi": 65,
  "ema_short": 45050,
  "ema_long": 44900,
  "supertrend": "BULLISH",
  "vwap": 44950,
  "volatility": 1.5,
  "trend": "BULLISH",
  "pcr_ratio": 0.9
}
```

ChatGPT responds with:

```json
{
  "action": "BUY",
  "confidence": 0.85,
  "reason": "Strong bullish momentum with RSI in favorable zone",
  "risk_level": "LOW"
}
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Database Connection Error

```bash
# Check PostgreSQL is running
docker-compose ps postgres

# Verify credentials in .env
DATABASE_URL=postgresql+asyncpg://trader:password@localhost:5432/auto_trader
```

#### 2. Kite API Not Connected

- Verify API key and secret are correct
- Ensure access token is valid (tokens expire daily)
- Check Kite Connect API is operational

#### 3. ChatGPT API Errors

- Verify OpenAI API key is valid
- Check you have sufficient API credits
- Ensure model name is correct (gpt-4-turbo-preview)

#### 4. No Trades Executing

- Check if within trading hours
- Verify not in no-trade zone
- Check daily limits not exceeded
- Review AI confidence threshold settings
- Check logs for detailed errors

## 📈 Performance Optimization

### Database

- Use connection pooling (configured by default)
- Add indexes for frequently queried columns
- Regular VACUUM and ANALYZE

### Application

- Use async operations throughout
- Cache frequently accessed data
- Optimize indicator calculations
- Limit API calls to Kite/OpenAI

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Zerodha Kite Connect](https://kite.trade/) for trading API
- [OpenAI](https://openai.com/) for ChatGPT API
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- Indian trading community for insights and feedback

## 📞 Support

For issues, questions, or suggestions:

- Open an issue on GitHub
- Check documentation in `/docs` folder
- Review API documentation at `/docs` endpoint

## ⚖️ Legal Notice

This software is provided "as is" without warranty of any kind. The authors and contributors are not registered financial advisors. Trading involves risk, and you should never trade with money you cannot afford to lose.

---

**Made with ❤️ for the Indian trading community**

**Remember: Always start with Paper Trading! 📝**
