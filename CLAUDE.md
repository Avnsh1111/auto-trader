# CLAUDE.md - AI Assistant Guide

**Version:** 1.0.0
**Last Updated:** 2026-01-22
**Purpose:** Comprehensive guide for AI assistants working on the Auto-Trading System

---

## 📋 Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture & Design](#architecture--design)
3. [Directory Structure](#directory-structure)
4. [Key Components](#key-components)
5. [Development Workflows](#development-workflows)
6. [Code Conventions](#code-conventions)
7. [Common Tasks](#common-tasks)
8. [Testing Guidelines](#testing-guidelines)
9. [Deployment](#deployment)
10. [Safety & Security](#safety--security)
11. [AI Assistant Guidelines](#ai-assistant-guidelines)

---

## 🎯 Project Overview

### What This Is

An **AI-powered automated trading system** for Bank Nifty options on the Indian stock market. The system uses:
- **Zerodha Kite Connect API** for market data and order execution
- **OpenAI ChatGPT** for intelligent trading signals
- **FastAPI** for backend REST API
- **PostgreSQL** for data persistence
- **Technical indicators** (RSI, EMA, VWAP, SuperTrend) for analysis

### Trading Modes

- **Paper Trading (DEFAULT)**: Simulated trades, no real money, safe for testing
- **Live Trading**: Real market orders with actual money (REQUIRES EXTREME CAUTION)

### Core Features

✅ Dual trading modes (paper/live)
✅ AI-driven decision making via ChatGPT
✅ Comprehensive risk management (daily limits, stop-loss, targets)
✅ Bank Nifty specialization (automatic expiry detection, strike selection)
✅ Real-time dashboard with WebSocket updates
✅ RESTful API for programmatic control
✅ Docker deployment support
✅ Automated trading scheduler
✅ Complete audit trail in PostgreSQL

---

## 🏗️ Architecture & Design

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Web Dashboard (HTML/JS)                   │
│                  Real-time updates via REST API              │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│                    FastAPI Application                       │
│                    (app/main.py)                            │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              API Routes (app/api/routes.py)          │  │
│  └────────────┬─────────────────────────────────────────┘  │
│               │                                              │
│  ┌────────────▼─────────────────────────────────────────┐  │
│  │      Trading Service (app/services/trading_service.py)│  │
│  │              Main orchestrator for all operations     │  │
│  └─┬────┬────┬────┬────┬────────────────────────────────┘  │
│    │    │    │    │    │                                    │
│  ┌─▼──┐┌▼──┐┌▼──┐┌▼──┐┌▼────┐                             │
│  │Kite││AI ││Str││Risk││Order│  Core Components             │
│  │Cli ││Eng││gy ││Mgr ││Mgr  │  (app/core/)                │
│  └────┘└───┘└───┘└────┘└─────┘                             │
└──────────────────────────┬──────────────────────────────────┘
                           │
         ┌─────────────────┼─────────────────┐
         │                 │                 │
    ┌────▼────┐      ┌─────▼─────┐    ┌─────▼─────┐
    │  Kite   │      │  OpenAI   │    │PostgreSQL │
    │ Connect │      │  ChatGPT  │    │ Database  │
    │   API   │      │    API    │    │           │
    └─────────┘      └───────────┘    └───────────┘
```

### Layered Architecture

1. **Presentation Layer** (`app/api/routes.py`, `app/dashboard/`)
   - REST API endpoints
   - Web dashboard UI
   - Request validation
   - Response formatting

2. **Service Layer** (`app/services/`)
   - Business logic orchestration
   - Trading workflow coordination
   - Transaction management

3. **Core Layer** (`app/core/`)
   - Kite API client wrapper
   - AI engine (ChatGPT integration)
   - Strategy engine (technical analysis)
   - Risk management system
   - Order execution management

4. **Data Layer** (`app/models/`, `app/database.py`)
   - SQLAlchemy ORM models
   - Database connections
   - Data persistence

5. **Configuration Layer** (`app/config/`)
   - Environment-based settings
   - Validation with Pydantic
   - Type-safe configuration

---

## 📁 Directory Structure

```
auto-trader/
├── app/                           # Main application code
│   ├── __init__.py
│   ├── main.py                   # FastAPI application entry point
│   ├── database.py               # Database connection & initialization
│   ├── scheduler.py              # APScheduler for automated trading
│   ├── websocket_manager.py      # WebSocket connection management
│   │
│   ├── api/                      # API endpoints
│   │   ├── __init__.py
│   │   └── routes.py             # All REST API routes
│   │
│   ├── config/                   # Configuration management
│   │   ├── __init__.py
│   │   └── settings.py           # Pydantic settings (loads from .env)
│   │
│   ├── core/                     # Core business logic
│   │   ├── __init__.py
│   │   ├── kite_client.py        # Zerodha Kite Connect wrapper
│   │   ├── ai_engine.py          # ChatGPT integration
│   │   ├── strategy.py           # Technical analysis engine
│   │   ├── risk_manager.py       # Risk management system
│   │   └── order_manager.py      # Order execution (paper/live)
│   │
│   ├── models/                   # Database models
│   │   ├── __init__.py
│   │   ├── base.py               # SQLAlchemy base
│   │   ├── user.py               # User model
│   │   ├── trade.py              # Trade model
│   │   ├── daily_stats.py        # Daily statistics
│   │   └── log.py                # Application logs
│   │
│   ├── services/                 # Service layer
│   │   ├── __init__.py
│   │   └── trading_service.py    # Main trading orchestrator
│   │
│   └── dashboard/                # Frontend dashboard
│       ├── index.html            # Main dashboard page
│       └── static/               # Static assets (if any)
│
├── scripts/                      # Utility scripts
│   ├── start_paper.py            # Launch paper trading
│   ├── start_live.py             # Launch live trading (with warnings)
│   ├── generate_access_token.py  # Generate Kite access token
│   ├── init_database.py          # Initialize database tables
│   └── clear_all_data.py         # Clear all trading data
│
├── tests/                        # Unit & integration tests
│   ├── __init__.py
│   ├── test_ai_engine.py         # AI engine tests
│   ├── test_risk_manager.py      # Risk manager tests
│   └── test_strategy.py          # Strategy engine tests
│
├── docs/                         # Detailed documentation
│   ├── AUTO_TRADING.md           # Auto-trading setup
│   ├── CHATGPT_PROMPT.md         # AI prompt engineering
│   ├── DATABASE_CLEANUP.md       # Database maintenance
│   ├── DEBUGGING_GUIDE.md        # Debugging tips
│   ├── DEPLOYMENT.md             # Production deployment
│   ├── KITE_SETUP.md             # Zerodha API setup
│   ├── REALTIME_DASHBOARD.md     # Dashboard features
│   ├── RISK_DISCLAIMER.md        # Legal & risk warnings
│   └── TRADING_FLOW.md           # Trading workflow details
│
├── .env                          # Environment variables (NOT in git)
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore rules
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Docker image definition
├── docker-compose.yml            # Multi-container setup
├── alembic.ini                   # Database migration config
├── LICENSE                       # MIT license
├── README.md                     # Main project documentation
├── START_HERE.md                 # Quick start guide
├── PROJECT_SUMMARY.md            # Project overview
├── QUICKSTART.md                 # 10-minute setup
└── CLAUDE.md                     # This file (AI assistant guide)
```

---

## 🔑 Key Components

### 1. Configuration (`app/config/settings.py`)

**Purpose:** Centralized configuration management using Pydantic Settings

**Key Features:**
- Loads all settings from `.env` file
- Type validation with Pydantic
- Safe defaults for paper trading
- Properties for computed values (`is_live_trading`, `is_paper_trading`)
- Timezone-aware configuration

**Important Settings:**
```python
# Trading mode control
trading_mode: "paper" | "live"
live_trading_enabled: bool  # Both must be true for live trading

# API credentials
kite_api_key, kite_api_secret, kite_access_token
openai_api_key

# Risk limits
max_daily_profit, max_daily_loss, max_trades_per_day
stop_loss_percent, target_profit_percent

# Trading parameters
trading_symbol: "BANKNIFTY"
user_budget: float
strike_selection: "ATM" | "ITM1" | "ITM2" | "OTM1" | "OTM2"
```

**Usage:**
```python
from app.config import settings

if settings.is_live_trading:
    # Live trading logic
else:
    # Paper trading logic
```

### 2. Kite Client (`app/core/kite_client.py`)

**Purpose:** Wrapper for Zerodha Kite Connect API

**Key Methods:**
- `initialize()`: Connect to Kite API
- `get_ltp(symbol)`: Get last traded price
- `get_quote(symbol)`: Get detailed quote
- `get_historical_data()`: Fetch OHLC data
- `get_instruments(exchange)`: Get all tradable instruments
- `get_bank_nifty_atm_strike()`: Calculate ATM strike
- `place_order()`: Execute market/limit orders
- `get_positions()`: Fetch open positions
- `get_margins()`: Get account margins

**Important Notes:**
- Access tokens expire daily and must be regenerated
- All methods have error handling and retry logic
- Returns `None` on failure (paper trading fallback)

### 3. AI Engine (`app/core/ai_engine.py`)

**Purpose:** ChatGPT integration for trading signals

**Process:**
1. Accepts market context (prices, indicators, trends)
2. Sends structured prompt to ChatGPT
3. Enforces JSON-only responses
4. Validates signal structure
5. Checks confidence threshold
6. Filters by acceptable risk levels

**Signal Format:**
```python
{
    "action": "BUY" | "SELL" | "HOLD",
    "confidence": float,  # 0.0 to 1.0
    "reason": str,
    "risk_level": "LOW" | "MEDIUM" | "HIGH"
}
```

**Configuration:**
- `openai_model`: Default "gpt-4o-mini"
- `ai_confidence_threshold`: Minimum 0.7
- `acceptable_risk_levels`: "LOW,MEDIUM"

### 4. Strategy Engine (`app/core/strategy.py`)

**Purpose:** Technical analysis and indicator calculations

**Indicators Implemented:**
- **RSI** (Relative Strength Index): 14-period default
- **EMA** (Exponential Moving Average): 9 & 21 periods
- **VWAP** (Volume Weighted Average Price)
- **SuperTrend**: Trend following indicator
- **Volatility**: Standard deviation calculation
- **Support/Resistance**: Price level detection

**Key Methods:**
- `calculate_rsi(prices)`: Returns RSI value
- `calculate_ema(prices, period)`: Returns EMA
- `calculate_vwap(df)`: Returns VWAP
- `calculate_supertrend(df)`: Returns trend direction
- `is_trading_time()`: Validates trading hours
- `is_no_trade_zone()`: Checks exclusion periods

**Trading Time Rules:**
- Trading hours: 09:20 - 15:15 IST
- No-trade zone: 09:15 - 09:30 (market open volatility)
- No-trade zone: 15:15+ (market close)

### 5. Risk Manager (`app/core/risk_manager.py`)

**Purpose:** Enforce all risk limits and safety checks

**Risk Checks:**
1. **Daily Profit Limit**: Auto-stop when reached
2. **Daily Loss Limit**: Auto-stop when reached
3. **Max Trades Per Day**: Prevent over-trading
4. **Per-Trade Loss Limit**: Individual trade risk
5. **Stop Loss**: Automatic exit on loss threshold
6. **Target Profit**: Automatic exit on profit target
7. **Trailing Stop Loss**: Lock in profits

**Key Methods:**
- `can_trade(db)`: Master check for all limits
- `calculate_stop_loss(entry_price)`: Calculate SL price
- `calculate_target(entry_price)`: Calculate target price
- `update_daily_stats(db, trade)`: Update P&L stats
- `is_stop_loss_hit(trade, current_price)`: Check SL breach
- `is_target_hit(trade, current_price)`: Check target hit

**Database Tracking:**
- All limits tracked in `daily_stats` table
- Real-time P&L calculation
- Historical statistics for analysis

### 6. Order Manager (`app/core/order_manager.py`)

**Purpose:** Execute and manage orders (paper/live)

**Paper Trading:**
- Simulates order execution
- Applies configurable slippage (default 0.5%)
- Calculates brokerage (default ₹20)
- Stores simulated trades in database
- No real market impact

**Live Trading:**
- Places actual orders via Kite API
- Retry logic for failed orders
- Order status tracking
- Real P&L from broker

**Key Methods:**
- `execute_trade(db, signal, instrument, user)`: Main entry point
- `place_paper_trade()`: Simulated execution
- `place_live_trade()`: Real market order
- `close_trade(db, trade)`: Exit position
- `calculate_pnl(trade, exit_price)`: P&L calculation

### 7. Trading Service (`app/services/trading_service.py`)

**Purpose:** Orchestrate complete trading workflow

**Trading Cycle Steps:**
1. Load user and validate
2. Check risk limits (can we trade today?)
3. Validate trading time (market hours)
4. Select instrument (Bank Nifty strike)
5. Fetch market data (OHLC, quotes)
6. Calculate technical indicators
7. Get AI signal from ChatGPT
8. Validate signal (confidence, risk level)
9. Calculate position size (lots based on budget)
10. Final risk checks
11. Execute trade (paper/live)
12. Update database and statistics

**Monitoring:**
- Continuous monitoring of open trades
- Automatic SL/target execution
- Real-time P&L updates
- Trade history logging

---

## 💻 Development Workflows

### Setting Up Development Environment

1. **Clone Repository**
   ```bash
   git clone <repository-url>
   cd auto-trader
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # OR
   venv\Scripts\activate  # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup Database**
   ```bash
   # Start PostgreSQL via Docker
   docker-compose up -d postgres

   # OR use local PostgreSQL
   # Create database manually
   ```

5. **Configure Environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

6. **Initialize Database**
   ```bash
   python -m uvicorn app.main:app --reload
   # Tables auto-created on first run
   ```

### Running the Application

**Development Mode:**
```bash
# With auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# View logs
tail -f logs/trading_system.log
```

**Production Mode:**
```bash
# Using Docker Compose
docker-compose up -d

# Or direct uvicorn
uvicorn app.main:app --workers 4 --host 0.0.0.0 --port 8000
```

**Paper Trading Script:**
```bash
python scripts/start_paper.py
```

**Live Trading Script (CAUTION):**
```bash
python scripts/start_live.py
# Will require multiple confirmations
```

### Making Code Changes

**General Workflow:**

1. **Read Before Modifying**
   - Always read the file you're about to modify
   - Understand the existing logic and patterns
   - Check for dependencies and impacts

2. **Follow Existing Patterns**
   - Match the coding style of the file
   - Use similar error handling patterns
   - Maintain consistency with existing functions

3. **Update Related Files**
   - If modifying models, update migrations
   - If changing API routes, update documentation
   - If modifying config, update .env.example

4. **Test Your Changes**
   - Run unit tests: `pytest tests/ -v`
   - Test manually via dashboard
   - Check logs for errors

5. **Update Documentation**
   - Update docstrings for modified functions
   - Update README.md if user-facing changes
   - Update CLAUDE.md if architectural changes

### Git Workflow

```bash
# Create feature branch
git checkout -b claude/feature-name

# Make changes and commit
git add .
git commit -m "Description of changes"

# Push to remote
git push -u origin claude/feature-name

# Create pull request (if applicable)
```

---

## 📝 Code Conventions

### Python Style

- **PEP 8 Compliance**: Follow Python style guide
- **Type Hints**: Use type annotations for all functions
- **Docstrings**: Document all classes and public methods
- **Async/Await**: Use async patterns throughout
- **Logging**: Use structured logging, never `print()`

**Example:**
```python
async def calculate_rsi(prices: List[float], period: int = 14) -> Optional[float]:
    """
    Calculate Relative Strength Index

    Args:
        prices: List of closing prices
        period: RSI period (default 14)

    Returns:
        RSI value between 0-100, or None if insufficient data
    """
    try:
        # Implementation
        return rsi_value
    except Exception as e:
        logger.error(f"RSI calculation failed: {e}")
        return None
```

### Error Handling

**Always use try-except blocks:**
```python
try:
    result = await some_operation()
except SpecificException as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
    return None
except Exception as e:
    logger.critical(f"Unexpected error: {e}", exc_info=True)
    raise
```

**Return `None` or empty dict on failure:**
- Allows graceful degradation
- Enables fallback to simulated data
- Prevents cascading failures

### Database Operations

**Always use async context:**
```python
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

async def get_user(db: AsyncSession, user_id: int):
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    return result.scalar_one_or_none()
```

**Use transactions for multi-step operations:**
```python
async with db.begin():
    # Multiple operations
    await db.flush()
```

### Configuration Access

**Always use settings object:**
```python
from app.config import settings

# Good
if settings.is_live_trading:
    do_live_thing()

# Bad
if os.getenv("TRADING_MODE") == "live":
    do_live_thing()
```

### Logging Standards

**Log Levels:**
- `DEBUG`: Detailed diagnostic info
- `INFO`: General operational messages
- `WARNING`: Warning but system continues
- `ERROR`: Error occurred, operation failed
- `CRITICAL`: System failure, cannot continue

**Format:**
```python
logger.info("✓ Operation successful")
logger.warning("⚠ Warning condition detected")
logger.error("✗ Operation failed: {error}")
```

### API Response Format

**Success Response:**
```python
{
    "success": true,
    "data": {...},
    "message": "Optional message"
}
```

**Error Response:**
```python
{
    "success": false,
    "error": "Error description",
    "stage": "Where it failed",
    "details": {...}
}
```

---

## 🛠️ Common Tasks

### Adding a New API Endpoint

1. **Add route to `app/api/routes.py`:**
```python
@router.get("/new-endpoint")
async def new_endpoint(db: AsyncSession = Depends(get_db)):
    """Endpoint documentation"""
    try:
        # Implementation
        return {"success": True, "data": result}
    except Exception as e:
        logger.error(f"Endpoint failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

2. **Test the endpoint:**
```bash
curl http://localhost:8000/api/new-endpoint
```

3. **Check auto-generated docs:**
   - Visit `http://localhost:8000/docs`
   - Verify endpoint appears correctly

### Adding a New Configuration Parameter

1. **Add to `app/config/settings.py`:**
```python
new_parameter: str = Field(default="default_value")
```

2. **Add to `.env.example`:**
```bash
NEW_PARAMETER=default_value
```

3. **Document in `ENV_VARIABLES.md`:**
```markdown
### NEW_PARAMETER
Description of the parameter
- Default: `default_value`
- Type: string
- Required: No
```

### Adding a New Database Model

1. **Create model in `app/models/`:**
```python
from app.models.base import Base
from sqlalchemy import Column, Integer, String

class NewModel(Base):
    __tablename__ = "new_table"

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
```

2. **Import in `app/models/__init__.py`:**
```python
from app.models.new_model import NewModel
```

3. **Create migration (if using Alembic):**
```bash
alembic revision --autogenerate -m "Add new_table"
alembic upgrade head
```

4. **Or let SQLAlchemy auto-create:**
   - Tables auto-created on app startup
   - Check `app/database.py` for `create_all()` logic

### Adding a New Technical Indicator

1. **Add method to `app/core/strategy.py`:**
```python
def calculate_new_indicator(self, prices: List[float]) -> Optional[float]:
    """
    Calculate new indicator

    Args:
        prices: Price data

    Returns:
        Indicator value or None
    """
    try:
        # Calculation logic
        return value
    except Exception as e:
        logger.error(f"Indicator calculation failed: {e}")
        return None
```

2. **Add to market analysis in `trading_service.py`:**
```python
indicators['new_indicator'] = self.strategy.calculate_new_indicator(prices)
```

3. **Update AI prompt to include new indicator:**
   - Modify `app/core/ai_engine.py`
   - Add indicator to market context sent to ChatGPT

### Modifying Risk Parameters

1. **Update `app/config/settings.py`:**
```python
# Change default values
max_daily_profit: float = Field(default=10000.0)  # Changed
```

2. **Update `.env` file:**
```bash
MAX_DAILY_PROFIT=10000
```

3. **Test risk checks:**
```python
# In trading_service.py
can_trade = await self.risk.can_trade(db)
# Verify new limits enforced
```

### Testing AI Prompts

1. **Modify prompt in `app/core/ai_engine.py`:**
```python
prompt = f"""
Your updated prompt structure here...
Market Context: {market_context}
"""
```

2. **Test via API:**
```bash
curl -X POST http://localhost:8000/api/trading/execute
```

3. **Check logs for AI response:**
```bash
grep "AI Signal" logs/trading_system.log
```

4. **Review `docs/CHATGPT_PROMPT.md` for best practices**

### Database Maintenance

**Clear all data:**
```bash
python scripts/clear_all_data.py
```

**View recent trades:**
```bash
psql -U trader -d auto_trader -c "SELECT * FROM trades ORDER BY created_at DESC LIMIT 10;"
```

**Check daily stats:**
```bash
psql -U trader -d auto_trader -c "SELECT * FROM daily_stats WHERE date = CURRENT_DATE;"
```

**Backup database:**
```bash
pg_dump -U trader auto_trader > backup_$(date +%Y%m%d).sql
```

---

## 🧪 Testing Guidelines

### Running Tests

**All tests:**
```bash
pytest tests/ -v
```

**Specific test file:**
```bash
pytest tests/test_strategy.py -v
```

**With coverage:**
```bash
pytest tests/ --cov=app --cov-report=html
open htmlcov/index.html  # View coverage report
```

**Watch mode (auto-rerun on changes):**
```bash
pytest-watch tests/ -v
```

### Writing Tests

**Test file structure:**
```python
import pytest
from app.core.strategy import strategy_engine

@pytest.mark.asyncio
async def test_calculate_rsi():
    """Test RSI calculation"""
    prices = [100, 102, 101, 103, 105]
    rsi = strategy_engine.calculate_rsi(prices, period=14)

    assert rsi is not None
    assert 0 <= rsi <= 100
```

**Mock external APIs:**
```python
from unittest.mock import patch, MagicMock

@pytest.mark.asyncio
async def test_kite_api(mocker):
    """Test Kite API wrapper"""
    mock_kite = mocker.patch('app.core.kite_client.KiteConnect')
    mock_kite.return_value.ltp.return_value = {"NSE:BANKNIFTY": 45000}

    # Test your function
```

### Manual Testing

**Via Dashboard:**
1. Start server: `uvicorn app.main:app --reload`
2. Open: `http://localhost:8000`
3. Click "Execute Trade"
4. Monitor results in dashboard and logs

**Via API:**
```bash
# Health check
curl http://localhost:8000/api/health

# System status
curl http://localhost:8000/api/system/status

# Execute trade
curl -X POST http://localhost:8000/api/trading/execute

# Monitor trades
curl -X POST http://localhost:8000/api/trading/monitor

# View trades
curl http://localhost:8000/api/trades?limit=10
```

### Integration Testing

**Test complete workflow:**
```bash
# 1. Start fresh
python scripts/clear_all_data.py

# 2. Start server
uvicorn app.main:app --reload &

# 3. Execute trading cycle
curl -X POST http://localhost:8000/api/trading/execute

# 4. Check results
curl http://localhost:8000/api/trades?limit=1
curl http://localhost:8000/api/stats/today

# 5. Monitor open trade
curl -X POST http://localhost:8000/api/trading/monitor

# 6. Verify logs
tail -f logs/trading_system.log
```

---

## 🚀 Deployment

### Docker Deployment

**Build and run:**
```bash
# Build image
docker build -t auto-trader .

# Run with docker-compose
docker-compose up -d

# View logs
docker-compose logs -f trading_app

# Stop
docker-compose down
```

**Environment variables:**
- Create `.env` file with production credentials
- Never commit `.env` to version control
- Use Docker secrets for sensitive data in production

### Production Checklist

- [ ] All API keys configured correctly
- [ ] Database backed up regularly
- [ ] Logs rotated (use logrotate)
- [ ] HTTPS enabled (use Nginx reverse proxy)
- [ ] Firewall configured (only expose necessary ports)
- [ ] Monitoring setup (health checks, alerts)
- [ ] Error tracking (Sentry or similar)
- [ ] Trading limits set appropriately
- [ ] Emergency stop tested and accessible
- [ ] Paper trading tested for 2+ weeks minimum

### Server Requirements

**Minimum:**
- 1 CPU core
- 2 GB RAM
- 10 GB storage
- Ubuntu 20.04+ or similar

**Recommended:**
- 2 CPU cores
- 4 GB RAM
- 20 GB storage
- Docker installed

### Monitoring

**Health checks:**
```bash
# Application health
curl http://localhost:8000/api/health

# System status
curl http://localhost:8000/api/system/status
```

**Log monitoring:**
```bash
# Watch logs
tail -f logs/trading_system.log

# Error monitoring
grep -i error logs/trading_system.log
```

**Database monitoring:**
```bash
# Check trade count
psql -U trader -d auto_trader -c "SELECT COUNT(*) FROM trades;"

# Check today's P&L
psql -U trader -d auto_trader -c "SELECT * FROM daily_stats WHERE date = CURRENT_DATE;"
```

---

## 🔐 Safety & Security

### Critical Safety Rules

1. **NEVER modify trading mode checks**
   - Risk validation logic is intentionally strict
   - Dual-flag system (`trading_mode` + `live_trading_enabled`) is deliberate
   - Never bypass safety checks

2. **NEVER commit sensitive data**
   - `.env` file must stay in `.gitignore`
   - API keys, tokens, passwords never in code
   - Use environment variables for all secrets

3. **NEVER skip risk validation**
   - All trades must pass through `risk_manager.can_trade()`
   - Daily limits must be enforced
   - Stop-loss must be calculated and monitored

4. **ALWAYS test in paper mode first**
   - Minimum 2 weeks of paper trading
   - Verify profitability before live trading
   - Understand all risks

5. **ALWAYS log critical operations**
   - Every trade execution
   - Every risk check result
   - Every error condition
   - Every configuration change

### Security Best Practices

**API Key Management:**
```python
# Good - from environment
kite_api_key = settings.kite_api_key

# Bad - hardcoded
kite_api_key = "abc123xyz"  # NEVER DO THIS
```

**Database Credentials:**
```python
# Good - from environment
database_url = settings.database_url

# Bad - hardcoded
database_url = "postgresql://user:pass@host/db"  # NEVER
```

**Access Token Handling:**
- Kite access tokens expire daily
- Regenerate using `scripts/generate_access_token.py`
- Never share or commit tokens
- Consider encryption at rest for tokens

**Live Trading Safety:**
```python
# Multiple safety checks
if settings.is_live_trading:
    logger.warning("⚠️ LIVE TRADING MODE - REAL MONEY AT RISK")
    # Additional confirmations
    # Extra validation
    # Enhanced logging
```

### Code Review Checklist

Before making changes to critical components:

**Risk Management (`app/core/risk_manager.py`):**
- [ ] Daily limits still enforced?
- [ ] Stop-loss logic unchanged?
- [ ] No bypass mechanisms added?
- [ ] All edge cases handled?

**Order Execution (`app/core/order_manager.py`):**
- [ ] Paper/live mode properly distinguished?
- [ ] Order validation still present?
- [ ] Error handling robust?
- [ ] Logging comprehensive?

**Configuration (`app/config/settings.py`):**
- [ ] Safe defaults maintained?
- [ ] Validation logic intact?
- [ ] Type safety preserved?
- [ ] Required fields enforced?

---

## 🤖 AI Assistant Guidelines

### When Working on This Codebase

**DO:**
- ✅ Read files before modifying them
- ✅ Follow existing code patterns and style
- ✅ Maintain comprehensive error handling
- ✅ Add logging for new operations
- ✅ Update docstrings for modified functions
- ✅ Test changes in paper mode first
- ✅ Ask clarifying questions about requirements
- ✅ Preserve safety mechanisms
- ✅ Update documentation when needed
- ✅ Use type hints for new functions

**DON'T:**
- ❌ Bypass risk management checks
- ❌ Remove safety validations
- ❌ Hardcode sensitive data (API keys, tokens)
- ❌ Skip error handling
- ❌ Remove logging statements
- ❌ Make assumptions about trading logic
- ❌ Modify live trading code without extreme caution
- ❌ Delete or modify safety warnings
- ❌ Change configuration defaults without discussion
- ❌ Introduce breaking changes without notice

### Understanding User Intent

**When user says "fix trading":**
- Could mean: fix bugs, improve strategy, adjust parameters
- Always clarify what specific aspect needs fixing

**When user says "make it profitable":**
- Caution: No system guarantees profit
- Suggest: parameter tuning, strategy optimization, backtesting
- Never: Remove risk limits, bypass safety checks

**When user says "enable live trading":**
- Verify: Has paper trading been tested extensively?
- Warn: About risks and capital requirements
- Guide: Through proper enabling process
- Document: All changes made

### Common Modification Scenarios

**Adjusting Risk Parameters:**
```python
# User wants higher daily profit limit
# 1. Update settings.py default
max_daily_profit: float = Field(default=10000.0)

# 2. Update .env.example
MAX_DAILY_PROFIT=10000

# 3. Inform user to update their .env
# 4. Explain impact and risks
```

**Adding New Indicator:**
```python
# 1. Add calculation to strategy.py
# 2. Include in market context for AI
# 3. Update AI prompt to consider it
# 4. Test with paper trading
# 5. Document the indicator
```

**Modifying AI Behavior:**
```python
# 1. Update prompt in ai_engine.py
# 2. Test with multiple scenarios
# 3. Validate JSON response format unchanged
# 4. Ensure confidence/risk still returned
# 5. Log changes for debugging
```

### Code Quality Standards

**Every function should have:**
1. Type hints for parameters and return value
2. Docstring explaining purpose and behavior
3. Try-except blocks for error handling
4. Logging at appropriate levels
5. Return value on success and failure paths

**Example:**
```python
async def calculate_indicator(
    prices: List[float],
    period: int = 14
) -> Optional[float]:
    """
    Calculate technical indicator

    Args:
        prices: List of closing prices
        period: Calculation period

    Returns:
        Indicator value or None on error
    """
    try:
        if len(prices) < period:
            logger.warning(f"Insufficient data for indicator (need {period}, got {len(prices)})")
            return None

        # Calculation
        value = perform_calculation(prices, period)

        logger.debug(f"Indicator calculated: {value}")
        return value

    except Exception as e:
        logger.error(f"Indicator calculation failed: {e}", exc_info=True)
        return None
```

### Testing Your Changes

**Before committing code:**

1. **Syntax check:**
   ```bash
   python -m py_compile app/modified_file.py
   ```

2. **Import test:**
   ```bash
   python -c "from app.module import function"
   ```

3. **Unit tests:**
   ```bash
   pytest tests/test_related.py -v
   ```

4. **Integration test:**
   ```bash
   # Start server
   uvicorn app.main:app --reload

   # Test endpoint
   curl -X POST http://localhost:8000/api/trading/execute
   ```

5. **Log verification:**
   ```bash
   tail -f logs/trading_system.log
   # Check for errors or warnings
   ```

### Documentation Updates

**When modifying functionality:**

1. **Update docstrings** in the modified function
2. **Update CLAUDE.md** if architectural changes
3. **Update README.md** if user-facing changes
4. **Update relevant docs/** files for detailed changes
5. **Update .env.example** if new configuration added

### Debugging Assistance

**Common issues and solutions:**

1. **Import errors:**
   - Check `__init__.py` files exist
   - Verify imports use `app.` prefix
   - Ensure virtual environment activated

2. **Database connection errors:**
   - Verify PostgreSQL is running: `docker-compose ps`
   - Check DATABASE_URL in `.env`
   - Test connection: `psql -U trader -d auto_trader`

3. **Kite API errors:**
   - Verify API key and secret
   - Check access token validity (expires daily)
   - Confirm Kite Connect API is operational

4. **ChatGPT API errors:**
   - Verify OpenAI API key
   - Check API credits available
   - Confirm model name is correct

5. **Trading not executing:**
   - Check trading hours (09:20 - 15:15 IST)
   - Verify not in no-trade zone
   - Check daily limits not exceeded
   - Review AI confidence threshold

**Debugging workflow:**
```bash
# 1. Check system status
curl http://localhost:8000/api/system/status | python -m json.tool

# 2. Review recent logs
tail -n 100 logs/trading_system.log

# 3. Check database state
psql -U trader -d auto_trader -c "SELECT * FROM daily_stats WHERE date = CURRENT_DATE;"

# 4. Test individual components
pytest tests/test_specific.py -v -s

# 5. Enable debug logging
# In .env: LOG_LEVEL=DEBUG
```

---

## 📚 Additional Resources

### Key Documentation Files

1. **README.md** - Main project documentation
2. **START_HERE.md** - Quick start guide for new users
3. **QUICKSTART.md** - 10-minute setup guide
4. **PROJECT_SUMMARY.md** - Comprehensive project overview
5. **docs/TRADING_FLOW.md** - Detailed trading workflow
6. **docs/KITE_SETUP.md** - Zerodha API setup instructions
7. **docs/CHATGPT_PROMPT.md** - AI prompt engineering guide
8. **docs/DEPLOYMENT.md** - Production deployment guide
9. **docs/RISK_DISCLAIMER.md** - Legal and risk information
10. **ENV_VARIABLES.md** - All environment variables explained

### Important Concepts

**Bank Nifty Trading:**
- Weekly expiry on Wednesdays
- Lot size: 15 shares per lot (verify with exchange)
- Strike price intervals: 100 points
- Trading hours: 09:15 - 15:30 IST
- High volatility instrument (risk and opportunity)

**Options Trading Basics:**
- **ATM (At The Money)**: Strike = Spot price
- **ITM1 (In The Money 1)**: One strike in the money
- **OTM1 (Out The Money 1)**: One strike out of money
- **CE**: Call option (bullish)
- **PE**: Put option (bearish)

**Risk Management:**
- Position sizing: Based on budget and lot size
- Stop loss: Percentage-based exit on loss
- Target profit: Percentage-based exit on profit
- Trailing stop: Lock in profits as price moves favorably
- Daily limits: Prevent catastrophic losses

---

## 🔄 Version History

### v1.0.0 (Current)
- Initial comprehensive AI assistant guide
- Complete codebase documentation
- All major components documented
- Development workflows defined
- Safety guidelines established

---

## 📞 Getting Help

**For AI Assistants:**
- Read this CLAUDE.md file thoroughly before making changes
- Review relevant documentation in `docs/` folder
- Examine existing code patterns before implementing
- Test all changes in paper mode
- Ask clarifying questions about requirements

**For Users:**
- Check `README.md` for general usage
- See `START_HERE.md` for quick setup
- Review `docs/` folder for detailed guides
- Check `logs/trading_system.log` for debugging
- Visit `/docs` endpoint for API documentation

---

## ⚠️ Final Warnings

**FOR AI ASSISTANTS:**

This is a **financial trading system** that handles **real money** when in live mode.

- **Every code change has financial implications**
- **Safety mechanisms exist for a reason**
- **Never bypass risk management**
- **Always test in paper mode**
- **When in doubt, ask for clarification**

**Remember:**
- Paper trading is for learning and testing
- Live trading involves substantial risk
- No system guarantees profit
- Always prioritize user safety
- Document all significant changes

---

**This guide was created to help AI assistants work safely and effectively on this codebase while maintaining the highest standards of code quality and user safety.**

**Last Updated:** 2026-01-22
**Maintained by:** Project Contributors
**Status:** Active and Complete
