# 🔐 Environment Variables - Complete Reference

All environment variables used in the AI Auto Trading System.

---

## 📋 Copy This To Your .env File

```bash
# ============================================
# TRADING MODE (CRITICAL - START WITH PAPER!)
# ============================================
TRADING_MODE=paper
LIVE_TRADING_ENABLED=false

# ============================================
# ZERODHA KITE CONNECT API
# Get these from: https://developers.kite.trade/
# ============================================
KITE_API_KEY=
KITE_API_SECRET=
KITE_ACCESS_TOKEN=
KITE_USER_ID=

# ============================================
# OPENAI / CHATGPT API
# Get from: https://platform.openai.com/api-keys
# ============================================
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_MAX_TOKENS=1000
OPENAI_TEMPERATURE=0.2

# ============================================
# DATABASE CONFIGURATION
# IMPORTANT: Password must match docker-compose.yml
# For Docker: change_me_in_production
# For local: your PostgreSQL password
# ============================================
DATABASE_URL=postgresql+asyncpg://trader:change_me_in_production@localhost:5432/auto_trader
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20

# ============================================
# TRADING PARAMETERS
# ============================================
TRADING_SYMBOL=BANKNIFTY
TRADING_EXCHANGE=NFO
USER_BUDGET=50000
STRIKE_SELECTION=ATM
OPTION_TYPE=CE

# ============================================
# RISK MANAGEMENT (CRITICAL SAFETY SETTINGS)
# ============================================
MAX_DAILY_PROFIT=5000
MAX_DAILY_LOSS=3000
MAX_TRADES_PER_DAY=10
MAX_LOSS_PER_TRADE=1000
TRAILING_STOP_LOSS_PERCENT=2.0
STOP_LOSS_PERCENT=5.0
TARGET_PROFIT_PERCENT=10.0

# Trading time windows (HH:MM format in IST)
NO_TRADE_START_TIME=09:15
NO_TRADE_END_TIME=09:30
NO_TRADE_EOD_TIME=15:15
TRADING_START_TIME=09:20
TRADING_END_TIME=15:15

# ============================================
# AI STRATEGY PARAMETERS
# ============================================
AI_CONFIDENCE_THRESHOLD=0.7
ACCEPTABLE_RISK_LEVELS=LOW,MEDIUM
STRATEGY_REFRESH_INTERVAL=60

# Technical Indicators
RSI_PERIOD=14
RSI_OVERBOUGHT=70
RSI_OVERSOLD=30
EMA_SHORT=9
EMA_LONG=21
SUPERTREND_PERIOD=10
SUPERTREND_MULTIPLIER=3

# ============================================
# ORDER MANAGEMENT
# ============================================
DEFAULT_ORDER_TYPE=MARKET
ORDER_RETRY_COUNT=3
ORDER_RETRY_DELAY=2
ORDER_TIMEOUT=30
PAPER_TRADING_SLIPPAGE=0.5
PAPER_TRADING_BROKERAGE=20

# ============================================
# API & SECURITY
# Generate secure keys:
# python -c "import secrets; print(secrets.token_urlsafe(32))"
# python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
# ============================================
SECRET_KEY=change_this_to_random_secret_key_min_32_chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
ADMIN_USERNAME=admin
ADMIN_PASSWORD=change_this_password
ENCRYPTION_KEY=

# ============================================
# APPLICATION SETTINGS
# ============================================
APP_HOST=0.0.0.0
APP_PORT=8000
DEBUG=false
LOG_LEVEL=INFO
ENVIRONMENT=development

# ============================================
# MONITORING & ALERTS
# ============================================
ENABLE_PROMETHEUS=true
ENABLE_HEALTH_CHECK=true
ALERT_EMAIL=
ENABLE_EMAIL_ALERTS=false

# ============================================
# TIMEZONE
# ============================================
TIMEZONE=Asia/Kolkata
```

---

## 📖 Variable Descriptions

### 🎯 Trading Mode (CRITICAL)

| Variable | Default | Description |
|----------|---------|-------------|
| `TRADING_MODE` | `paper` | **paper** = simulated trading (safe), **live** = real money |
| `LIVE_TRADING_ENABLED` | `false` | Additional safety switch for live trading |

⚠️ **IMPORTANT**: Keep both as shown above for paper trading!

---

### 🔑 API Keys (Required for Full Functionality)

#### Zerodha Kite Connect

| Variable | Required | Description |
|----------|----------|-------------|
| `KITE_API_KEY` | Yes | Your Kite API key from developers.kite.trade |
| `KITE_API_SECRET` | Yes | Your Kite API secret |
| `KITE_ACCESS_TOKEN` | Yes | Daily access token (expires every day) |
| `KITE_USER_ID` | Optional | Your Zerodha user ID |

**Get these**: https://developers.kite.trade/

#### OpenAI ChatGPT

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | Your OpenAI API key |
| `OPENAI_MODEL` | No | GPT model to use (gpt-4-turbo-preview, gpt-3.5-turbo) |
| `OPENAI_MAX_TOKENS` | No | Maximum tokens per response |
| `OPENAI_TEMPERATURE` | No | Response randomness (0.0-1.0, lower = more consistent) |

**Get key**: https://platform.openai.com/api-keys

---

### 💾 Database Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | See below | PostgreSQL connection string |
| `DATABASE_POOL_SIZE` | `10` | Number of database connections in pool |
| `DATABASE_MAX_OVERFLOW` | `20` | Maximum overflow connections |

**DATABASE_URL Format**:
```
postgresql+asyncpg://USERNAME:PASSWORD@HOST:PORT/DATABASE
```

**For Docker** (default):
```bash
DATABASE_URL=postgresql+asyncpg://trader:change_me_in_production@localhost:5432/auto_trader
```

**For Local PostgreSQL**:
```bash
DATABASE_URL=postgresql+asyncpg://trader:your_password@localhost:5432/auto_trader
```

---

### 📊 Trading Parameters

| Variable | Default | Description |
|----------|---------|-------------|
| `TRADING_SYMBOL` | `BANKNIFTY` | Symbol to trade |
| `TRADING_EXCHANGE` | `NFO` | Exchange (NFO for F&O) |
| `USER_BUDGET` | `50000` | Budget per trade in rupees |
| `STRIKE_SELECTION` | `ATM` | ATM, ITM1, ITM2, OTM1, OTM2 |
| `OPTION_TYPE` | `CE` | CE (Call) or PE (Put) |

---

### 🛡️ Risk Management (CRITICAL)

| Variable | Default | Description |
|----------|---------|-------------|
| `MAX_DAILY_PROFIT` | `5000` | Stop trading when profit reaches this |
| `MAX_DAILY_LOSS` | `3000` | Stop trading when loss reaches this |
| `MAX_TRADES_PER_DAY` | `10` | Maximum number of trades per day |
| `MAX_LOSS_PER_TRADE` | `1000` | Maximum loss allowed per single trade |
| `TRAILING_STOP_LOSS_PERCENT` | `2.0` | Trailing stop loss percentage |
| `STOP_LOSS_PERCENT` | `5.0` | Fixed stop loss percentage |
| `TARGET_PROFIT_PERCENT` | `10.0` | Target profit percentage |

#### Trading Time Windows

| Variable | Default | Description |
|----------|---------|-------------|
| `NO_TRADE_START_TIME` | `09:15` | No-trade zone start (HH:MM) |
| `NO_TRADE_END_TIME` | `09:30` | No-trade zone end |
| `NO_TRADE_EOD_TIME` | `15:15` | No-trade before market close |
| `TRADING_START_TIME` | `09:20` | Start trading at this time |
| `TRADING_END_TIME` | `15:15` | Stop trading at this time |

---

### 🤖 AI Strategy Parameters

| Variable | Default | Description |
|----------|---------|-------------|
| `AI_CONFIDENCE_THRESHOLD` | `0.7` | Minimum AI confidence to trade (0.0-1.0) |
| `ACCEPTABLE_RISK_LEVELS` | `LOW,MEDIUM` | Comma-separated: LOW, MEDIUM, HIGH |
| `STRATEGY_REFRESH_INTERVAL` | `60` | Strategy refresh interval in seconds |

#### Technical Indicators

| Variable | Default | Description |
|----------|---------|-------------|
| `RSI_PERIOD` | `14` | RSI calculation period |
| `RSI_OVERBOUGHT` | `70` | RSI overbought threshold |
| `RSI_OVERSOLD` | `30` | RSI oversold threshold |
| `EMA_SHORT` | `9` | Short EMA period |
| `EMA_LONG` | `21` | Long EMA period |
| `SUPERTREND_PERIOD` | `10` | SuperTrend ATR period |
| `SUPERTREND_MULTIPLIER` | `3` | SuperTrend multiplier |

---

### 📦 Order Management

| Variable | Default | Description |
|----------|---------|-------------|
| `DEFAULT_ORDER_TYPE` | `MARKET` | MARKET or LIMIT |
| `ORDER_RETRY_COUNT` | `3` | Number of retry attempts |
| `ORDER_RETRY_DELAY` | `2` | Delay between retries (seconds) |
| `ORDER_TIMEOUT` | `30` | Order timeout (seconds) |
| `PAPER_TRADING_SLIPPAGE` | `0.5` | Slippage percentage for paper trading |
| `PAPER_TRADING_BROKERAGE` | `20` | Brokerage per order in paper trading |

---

### 🔐 Security Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | Change this! | JWT secret key (min 32 chars) |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token expiration time |
| `ADMIN_USERNAME` | `admin` | Admin username |
| `ADMIN_PASSWORD` | Change this! | Admin password |
| `ENCRYPTION_KEY` | Empty | Fernet encryption key for API keys |

**Generate Secure Keys**:
```bash
# Generate SECRET_KEY
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Generate ENCRYPTION_KEY
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

---

### ⚙️ Application Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `APP_HOST` | `0.0.0.0` | Application host |
| `APP_PORT` | `8000` | Application port |
| `DEBUG` | `false` | Enable debug mode (true/false) |
| `LOG_LEVEL` | `INFO` | DEBUG, INFO, WARNING, ERROR, CRITICAL |
| `ENVIRONMENT` | `development` | development, staging, production |

---

### 📈 Monitoring & Alerts

| Variable | Default | Description |
|----------|---------|-------------|
| `ENABLE_PROMETHEUS` | `true` | Enable Prometheus metrics |
| `ENABLE_HEALTH_CHECK` | `true` | Enable health check endpoint |
| `ALERT_EMAIL` | Empty | Email for alerts |
| `ENABLE_EMAIL_ALERTS` | `false` | Enable email notifications |

---

### 🌍 Timezone

| Variable | Default | Description |
|----------|---------|-------------|
| `TIMEZONE` | `Asia/Kolkata` | System timezone (Indian Standard Time) |

---

## 🚀 Quick Setup Guide

### 1. Create .env File

```bash
cd /Users/avinash/PhpstormProjects/slider
nano .env
```

### 2. Copy Template Above

Copy the complete configuration from the top of this document.

### 3. Update Critical Settings

**Minimum required changes**:

```bash
# 1. Fix database password (matches docker-compose.yml)
DATABASE_URL=postgresql+asyncpg://trader:change_me_in_production@localhost:5432/auto_trader

# 2. Add API keys (optional for paper trading)
KITE_API_KEY=your_kite_api_key
KITE_API_SECRET=your_kite_secret
KITE_ACCESS_TOKEN=your_access_token
OPENAI_API_KEY=your_openai_key
```

### 4. Save and Test

```bash
# Test configuration
venv/bin/python test_installation.py

# Start server
venv/bin/python -m uvicorn app.main:app --reload
```

---

## 🎯 Configuration Presets

### Conservative Trading (Low Risk)

```bash
USER_BUDGET=25000
MAX_DAILY_PROFIT=3000
MAX_DAILY_LOSS=2000
MAX_TRADES_PER_DAY=5
AI_CONFIDENCE_THRESHOLD=0.8
ACCEPTABLE_RISK_LEVELS=LOW
STOP_LOSS_PERCENT=3.0
```

### Moderate Trading (Default)

```bash
USER_BUDGET=50000
MAX_DAILY_PROFIT=5000
MAX_DAILY_LOSS=3000
MAX_TRADES_PER_DAY=10
AI_CONFIDENCE_THRESHOLD=0.7
ACCEPTABLE_RISK_LEVELS=LOW,MEDIUM
STOP_LOSS_PERCENT=5.0
```

### Aggressive Trading (High Risk)

```bash
USER_BUDGET=100000
MAX_DAILY_PROFIT=10000
MAX_DAILY_LOSS=5000
MAX_TRADES_PER_DAY=15
AI_CONFIDENCE_THRESHOLD=0.6
ACCEPTABLE_RISK_LEVELS=LOW,MEDIUM,HIGH
STOP_LOSS_PERCENT=7.0
```

---

## ⚠️ Important Notes

### Required vs Optional

**Required for Basic Operation**:
- `TRADING_MODE=paper`
- `LIVE_TRADING_ENABLED=false`
- `DATABASE_URL` (with correct password!)

**Required for Full Functionality**:
- `KITE_API_KEY`, `KITE_API_SECRET`, `KITE_ACCESS_TOKEN`
- `OPENAI_API_KEY`

**Optional (Have Good Defaults)**:
- All other variables

### Safety Reminders

1. ✅ **Always start with paper trading**
2. ✅ **Never commit .env to Git** (already in .gitignore)
3. ✅ **Use strong passwords in production**
4. ✅ **Keep API keys secure**
5. ✅ **Test thoroughly before live trading**

---

## 🔍 Verify Configuration

```bash
# Check if .env is loaded
venv/bin/python -c "from app.config import settings; print(f'Mode: {settings.trading_mode}')"

# Should output: Mode: paper

# Full configuration check
venv/bin/python test_installation.py
```

---

**Last Updated**: January 19, 2026  
**Total Variables**: 60+  
**Configuration Ready**: ✅
