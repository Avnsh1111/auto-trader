# Complete Installation & Testing Guide

This guide will walk you through installing and testing the AI Auto Trading System with **zero errors**.

## Prerequisites

### System Requirements
- **Python**: 3.11 or higher
- **Operating System**: macOS, Linux, or Windows
- **RAM**: Minimum 2GB
- **Storage**: 1GB free space

### Required Accounts & API Keys
- [ ] Zerodha trading account (for Kite Connect API)
- [ ] OpenAI account (for ChatGPT API)
- [ ] PostgreSQL database (or Docker)

---

## Step 1: Python Environment Setup

### Check Python Version

```bash
python3 --version
```

Should show: `Python 3.11.x` or higher

If not installed:
- **macOS**: `brew install python@3.11`
- **Ubuntu/Debian**: `sudo apt install python3.11 python3.11-venv`
- **Windows**: Download from [python.org](https://www.python.org/downloads/)

### Create Virtual Environment

```bash
# Navigate to project directory
cd /Users/avinash/PhpstormProjects/slider

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR
venv\Scripts\activate  # Windows
```

You should see `(venv)` in your terminal prompt.

---

## Step 2: Install Dependencies

### Update pip

```bash
pip install --upgrade pip
```

### Install Requirements

```bash
pip install -r requirements.txt
```

**Note**: Some packages may take time to install (pandas, numpy). Be patient.

### Optional: Install TA-Lib (for advanced indicators)

**macOS:**
```bash
brew install ta-lib
pip install ta-lib
```

**Ubuntu/Debian:**
```bash
sudo apt-get install libta-lib0-dev
pip install ta-lib
```

**Windows:**
Download wheel from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#ta-lib) and install:
```bash
pip install TA_Lib-0.4.28-cp311-cp311-win_amd64.whl
```

**Note**: TA-Lib is optional. The system works without it.

---

## Step 3: Database Setup

### Option A: Docker (Recommended - Easiest)

```bash
# Start PostgreSQL in Docker
docker-compose up -d postgres

# Verify it's running
docker-compose ps
```

**Default credentials:**
- Database: `auto_trader`
- User: `trader`
- Password: `password` (change in production!)
- Port: `5432`

### Option B: Local PostgreSQL Installation

**macOS:**
```bash
brew install postgresql@15
brew services start postgresql@15
```

**Ubuntu/Debian:**
```bash
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
```

**Create Database:**
```bash
# Connect to PostgreSQL
psql -U postgres

# In psql prompt:
CREATE DATABASE auto_trader;
CREATE USER trader WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE auto_trader TO trader;
\q
```

---

## Step 4: Configuration

### Copy Environment Template

```bash
cp .env.example .env
```

### Edit Configuration

Open `.env` in your editor and configure:

```bash
# CRITICAL: Start with paper trading!
TRADING_MODE=paper
LIVE_TRADING_ENABLED=false

# Database (use your actual credentials)
DATABASE_URL=postgresql+asyncpg://trader:password@localhost:5432/auto_trader

# Zerodha Kite Connect (get from https://developers.kite.trade)
KITE_API_KEY=your_api_key_here
KITE_API_SECRET=your_api_secret_here
KITE_ACCESS_TOKEN=your_access_token_here
KITE_USER_ID=your_user_id

# OpenAI ChatGPT (get from https://platform.openai.com)
OPENAI_API_KEY=your_openai_key_here
OPENAI_MODEL=gpt-4-turbo-preview

# Risk Parameters (adjust as needed)
USER_BUDGET=50000
MAX_DAILY_PROFIT=5000
MAX_DAILY_LOSS=3000
MAX_TRADES_PER_DAY=10
```

### Getting API Keys

#### Zerodha Kite Connect
1. Go to [https://developers.kite.trade/](https://developers.kite.trade/)
2. Sign in with Zerodha credentials
3. Create new app
4. Note API Key and Secret
5. See [docs/KITE_SETUP.md](docs/KITE_SETUP.md) for detailed steps

#### OpenAI API Key
1. Go to [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Sign in or create account
3. Click "Create new secret key"
4. Copy and save the key

---

## Step 5: Verify Installation

### Run Test Script

```bash
python test_installation.py
```

**Expected Output:**
```
==========================================================
AI Auto Trading System - Installation Test
==========================================================

Testing imports...
✓ FastAPI imported
✓ Uvicorn imported
✓ SQLAlchemy imported
✓ Pydantic imported
✓ Pandas imported
✓ NumPy imported
✓ OpenAI imported
✓ KiteConnect imported

Testing application imports...
✓ Settings imported
  - Trading mode: paper
  - Live trading: false
✓ Models imported
✓ Database module imported
✓ Kite client imported
  - Connected: True/False
✓ AI engine imported
  - OpenAI client initialized: True/False
✓ Strategy engine imported
✓ Risk manager imported
✓ Order manager imported
✓ Trading service imported
✓ API routes imported
✓ FastAPI app imported

Testing calculations...
✓ EMA calculation works: last value = 104.33
✓ RSI calculation works

Testing configuration...
✓ trading_mode is valid
✓ database_url is valid
✓ max_daily_loss is valid
✓ max_daily_profit is valid
✓ KITE_API_KEY is set
✓ OPENAI_API_KEY is set

==========================================================
✅ ALL TESTS PASSED

Your system is ready to use!

Next steps:
1. Configure .env with your API keys
2. Start PostgreSQL database
3. Run: python -m uvicorn app.main:app --reload
4. Visit: http://localhost:8000
```

### Troubleshooting Installation Test

#### Error: "ModuleNotFoundError"
```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Reinstall requirements
pip install -r requirements.txt
```

#### Error: Database connection failed
```bash
# Check PostgreSQL is running
docker-compose ps  # If using Docker
# OR
sudo systemctl status postgresql  # If local installation

# Check DATABASE_URL in .env is correct
```

#### Warning: API keys not set
This is OK for testing imports. You'll need them for actual trading.

---

## Step 6: Initialize Database

### Start the Application

```bash
python -m uvicorn app.main:app --reload
```

**Expected Output:**
```
INFO:     Will watch for changes in these directories: ['/Users/avinash/PhpstormProjects/slider']
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
============================================================
Starting AI-Driven Auto Trading System
Mode: PAPER
Live Trading: DISABLED
============================================================
INFO:     Database initialized successfully
INFO:     Application startup complete.
```

The database tables are created automatically on first startup!

### Verify Server is Running

Open browser: [http://localhost:8000](http://localhost:8000)

You should see the dashboard!

---

## Step 7: Test Basic Functionality

### Test 1: Health Check

```bash
curl http://localhost:8000/api/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "mode": "paper",
  "live_enabled": false,
  "timestamp": "2024-01-16T10:00:00+05:30"
}
```

### Test 2: System Status

```bash
curl http://localhost:8000/api/system/status
```

**Expected Response:**
```json
{
  "mode": "paper",
  "live_trading_enabled": false,
  "is_trading_stopped": false,
  "trading_time": true,
  "kite_connected": true,
  "daily_stats": null
}
```

### Test 3: Get Today's Stats

```bash
curl http://localhost:8000/api/stats/today
```

**Expected Response:**
```json
{
  "success": true,
  "stats": null,
  "message": "No stats for today"
}
```

This is normal - no trades yet!

---

## Step 8: Execute First Trade (Paper Mode)

### Via API

```bash
curl -X POST http://localhost:8000/api/trading/execute
```

**Possible Responses:**

**Success:**
```json
{
  "success": true,
  "message": "Trade executed successfully",
  "trade_id": 1,
  "signal": {
    "action": "BUY",
    "confidence": 0.85,
    "reason": "Strong bullish indicators...",
    "risk_level": "LOW"
  },
  "trade_details": {
    "symbol": "BANKNIFTY",
    "strike": 45100,
    "option_type": "CE",
    "entry_price": 250.5,
    "quantity": 2
  }
}
```

**No Trade (Outside Trading Hours):**
```json
{
  "success": false,
  "message": "Outside trading hours",
  "stage": "time_check"
}
```

**No Trade (AI Recommends Hold):**
```json
{
  "success": false,
  "message": "AI recommended HOLD",
  "stage": "signal_validation",
  "signal": {
    "action": "HOLD",
    "confidence": 0.65,
    "risk_level": "MEDIUM"
  }
}
```

### Via Dashboard

1. Open [http://localhost:8000](http://localhost:8000)
2. Click "Execute Trade" button
3. Check "Recent Trades" table

---

## Step 9: Verify Everything Works

### Check Trades

```bash
curl http://localhost:8000/api/trades?limit=10 | python -m json.tool
```

### Check Today's Stats

```bash
curl http://localhost:8000/api/stats/today | python -m json.tool
```

### Monitor Open Trades

```bash
curl -X POST http://localhost:8000/api/trading/monitor | python -m json.tool
```

---

## Step 10: Run Automated Trading (Optional)

### Paper Trading Script

```bash
python scripts/start_paper.py
```

This will:
- Run trading cycles every minute
- Execute trades based on AI signals
- Monitor open positions
- Respect all risk limits

**To stop**: Press `Ctrl+C`

---

## Common Issues & Solutions

### Issue 1: Import Errors

**Error:** `ModuleNotFoundError: No module named 'xyz'`

**Solution:**
```bash
# Ensure virtual environment is activated
source venv/bin/activate

# Reinstall specific package
pip install xyz

# Or reinstall all
pip install -r requirements.txt
```

### Issue 2: Database Connection Failed

**Error:** `could not connect to server: Connection refused`

**Solution:**
```bash
# Start PostgreSQL
docker-compose up -d postgres  # Docker
# OR
sudo systemctl start postgresql  # Local

# Check connection
psql -U trader -d auto_trader -h localhost
```

### Issue 3: Kite API Not Connected

**Error:** `Kite client not connected`

**Solution:**
1. Verify `KITE_API_KEY` and `KITE_ACCESS_TOKEN` in `.env`
2. Check access token is valid (expires daily)
3. See [docs/KITE_SETUP.md](docs/KITE_SETUP.md) for token generation

### Issue 4: OpenAI API Errors

**Error:** `Invalid API key` or `Rate limit exceeded`

**Solution:**
1. Verify `OPENAI_API_KEY` in `.env`
2. Check you have API credits at [platform.openai.com](https://platform.openai.com)
3. If rate limited, wait or upgrade plan

### Issue 5: No Trades Executing

**Possible Reasons:**
1. Outside trading hours (9:20 AM - 3:15 PM IST)
2. In no-trade zone (9:15-9:30 AM, after 3:15 PM)
3. AI confidence below threshold
4. Daily limits already reached
5. Risk validation failing

**Solution:**
```bash
# Check system status
curl http://localhost:8000/api/system/status

# Check logs
tail -f logs/trading_system.log

# Adjust thresholds in .env if needed
AI_CONFIDENCE_THRESHOLD=0.6  # Lower to accept more signals
```

---

## Running Tests

### Unit Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_strategy.py -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

**Expected Output:**
```
tests/test_strategy.py::TestStrategyEngine::test_calculate_rsi PASSED
tests/test_strategy.py::TestStrategyEngine::test_calculate_ema PASSED
tests/test_strategy.py::TestStrategyEngine::test_calculate_vwap PASSED
tests/test_risk_manager.py::TestRiskManager::test_calculate_stop_loss_buy PASSED
tests/test_ai_engine.py::TestAIEngine::test_validate_signal_valid PASSED

==================== 10 passed in 2.5s ====================
```

---

## Production Deployment

For production deployment, see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

Key changes for production:
1. Use strong passwords and secret keys
2. Enable HTTPS/SSL
3. Set up monitoring and alerts
4. Configure automatic backups
5. Use environment-specific `.env` files

---

## Next Steps

### For Learning & Testing
1. ✅ Run paper trading for 2+ weeks
2. ✅ Review all trades in dashboard
3. ✅ Understand AI reasoning
4. ✅ Adjust risk parameters
5. ✅ Test different strategies

### Before Live Trading
1. ⚠️ **Read [docs/RISK_DISCLAIMER.md](docs/RISK_DISCLAIMER.md)**
2. ⚠️ Verify paper trading is profitable
3. ⚠️ Understand all risks
4. ⚠️ Start with minimal budget
5. ⚠️ Monitor actively

---

## Support & Resources

### Documentation
- [README.md](README.md) - Main documentation
- [QUICKSTART.md](QUICKSTART.md) - Fast setup guide
- [docs/KITE_SETUP.md](docs/KITE_SETUP.md) - Kite API setup
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Production deployment
- [docs/CHATGPT_PROMPT.md](docs/CHATGPT_PROMPT.md) - AI optimization

### API Documentation
- FastAPI Docs: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

### Logs
- Application: `logs/trading_system.log`
- Database: Check PostgreSQL logs
- API: FastAPI console output

### Getting Help
1. Check documentation first
2. Review logs for errors
3. Test with `test_installation.py`
4. Open GitHub issue with details

---

## Checklist: Ready to Use?

- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] All dependencies installed (no errors)
- [ ] PostgreSQL running
- [ ] `.env` configured with API keys
- [ ] `test_installation.py` passes all tests
- [ ] Server starts without errors
- [ ] Dashboard accessible at localhost:8000
- [ ] Health check returns "healthy"
- [ ] First trade executed successfully
- [ ] Read RISK_DISCLAIMER.md

---

## System is Ready! 🎉

You can now:
- ✅ Execute paper trades safely
- ✅ Test strategies without risk
- ✅ Monitor performance
- ✅ Optimize parameters
- ✅ Learn algorithmic trading

**Remember**: Stay in paper trading mode until you're completely comfortable with the system!

---

**Last Updated**: January 2024  
**Version**: 1.0.0  
**Status**: Tested & Working
