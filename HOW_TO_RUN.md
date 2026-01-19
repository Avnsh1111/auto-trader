# 🚀 HOW TO RUN - Step-by-Step Guide

Complete instructions to run your AI Auto Trading System.

---

## ⚡ Quick Start (4 Commands)

```bash
# 1. Go to project directory
cd /Users/avinash/PhpstormProjects/slider

# 2. Activate virtual environment
source venv/bin/activate

# 3. Start database
docker-compose up -d postgres

# 4. Start server
venv/bin/python -m uvicorn app.main:app --reload
```

**Then open browser**: http://localhost:8000

**That's it! System is running!** 🎉

---

## 📋 Detailed Steps

### Step 1: Navigate to Project Directory

```bash
cd /Users/avinash/PhpstormProjects/slider
```

### Step 2: Activate Virtual Environment

```bash
source venv/bin/activate
```

✅ You should see `(venv)` in your terminal prompt.

### Step 3: Start PostgreSQL Database

**Option A: Using Docker (Recommended)**
```bash
docker-compose up -d postgres
```

**Option B: Using Local PostgreSQL**
```bash
# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql
```

**Verify database is running**:
```bash
# For Docker
docker-compose ps

# For local PostgreSQL
psql -U trader -d auto_trader -h localhost -c "SELECT 1;"
```

### Step 4: (Optional) Verify Installation

```bash
venv/bin/python test_installation.py
```

Expected output: `✅ ALL TESTS PASSED`

### Step 5: Start the Application Server

```bash
venv/bin/python -m uvicorn app.main:app --reload
```

**Expected output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Started reloader process
============================================================
Starting AI-Driven Auto Trading System
Mode: PAPER
Live Trading: DISABLED
============================================================
INFO:     Database initialized successfully
INFO:     Application startup complete.
```

### Step 6: Open Dashboard

Open your web browser and navigate to:

```
http://localhost:8000
```

You should see the trading dashboard! 🎨

### Step 7: Execute Your First Trade

**Option A: Via Dashboard**
- Click the **"Execute Trade"** button
- Watch the system analyze and execute

**Option B: Via API**
```bash
# Open a new terminal
curl -X POST http://localhost:8000/api/trading/execute
```

**Option C: Via Automated Script**
```bash
# In a new terminal (with venv activated)
venv/bin/python scripts/start_paper.py
```

---

## 🔄 Running Modes

### Mode 1: Manual Dashboard Control

**Best for**: Learning, testing individual trades

**Steps**:
1. Start server (steps 1-5 above)
2. Open dashboard (http://localhost:8000)
3. Click "Execute Trade" when you want to trade
4. Click "Monitor Trades" to check open positions

### Mode 2: Automated Trading

**Best for**: Continuous automated trading

**Steps**:
```bash
# After activating venv and starting database
venv/bin/python scripts/start_paper.py
```

This will:
- Execute trades every minute
- Monitor open positions automatically
- Respect all risk limits
- Run until you press Ctrl+C

### Mode 3: API Integration

**Best for**: Custom scripts, external integration

**Steps**:
```bash
# Start server first (steps 1-5)
# Then use API endpoints

# Execute trade
curl -X POST http://localhost:8000/api/trading/execute

# Get trades
curl http://localhost:8000/api/trades?limit=10

# System status
curl http://localhost:8000/api/system/status

# Emergency stop
curl -X POST http://localhost:8000/api/emergency/stop
```

---

## 🧪 Testing the System

### Quick Health Check

```bash
# Open new terminal
curl http://localhost:8000/api/health
```

**Expected response**:
```json
{
  "status": "healthy",
  "mode": "paper",
  "live_enabled": false,
  "timestamp": "2024-01-17T10:30:00+05:30"
}
```

### Verify All Components

```bash
curl http://localhost:8000/api/system/status | python -m json.tool
```

**Should show**:
- mode: "paper"
- live_trading_enabled: false
- kite_connected: true/false
- trading_time: true/false

### Execute Test Trade

```bash
curl -X POST http://localhost:8000/api/trading/execute | python -m json.tool
```

**Possible responses**:
1. **Success**: Trade executed
2. **No trade**: Outside trading hours
3. **No trade**: AI recommended HOLD
4. **No trade**: Risk limits

All are normal! The system is working correctly.

---

## 🛑 Stopping the System

### Stop the Server

Press `Ctrl+C` in the terminal where the server is running.

### Stop the Database

```bash
docker-compose down
```

Or for local PostgreSQL:
```bash
brew services stop postgresql
```

### Deactivate Virtual Environment

```bash
deactivate
```

---

## 📊 Monitoring While Running

### View Real-Time Logs

```bash
# In a new terminal
tail -f logs/trading_system.log
```

### Check Recent Trades

```bash
curl http://localhost:8000/api/trades?limit=5 | python -m json.tool
```

### Check Today's Stats

```bash
curl http://localhost:8000/api/stats/today | python -m json.tool
```

### View Dashboard

Always available at: http://localhost:8000

---

## ⚙️ Configuration (Optional)

Before starting, you can edit `.env` to customize:

```bash
# Open .env file
nano .env
# OR
code .env
```

### Key Settings:

```bash
# Trading mode (keep as paper!)
TRADING_MODE=paper
LIVE_TRADING_ENABLED=false

# Budget and risk limits
USER_BUDGET=50000
MAX_DAILY_PROFIT=5000
MAX_DAILY_LOSS=3000
MAX_TRADES_PER_DAY=10

# AI settings
AI_CONFIDENCE_THRESHOLD=0.7
ACCEPTABLE_RISK_LEVELS=LOW,MEDIUM

# Trading hours
TRADING_START_TIME=09:20
TRADING_END_TIME=15:15
```

---

## 🐛 Troubleshooting

### Issue: Port 8000 already in use

```bash
# Find what's using port 8000
lsof -i:8000

# Kill the process
kill -9 <PID>

# Start server again
venv/bin/python -m uvicorn app.main:app --reload
```

### Issue: Database connection failed

```bash
# Check if database is running
docker-compose ps

# Restart database
docker-compose restart postgres

# Check logs
docker-compose logs postgres
```

### Issue: "No module named 'app'"

```bash
# Make sure you're in project directory
pwd
# Should show: /Users/avinash/PhpstormProjects/slider

# Make sure venv is activated
echo $VIRTUAL_ENV
# Should show: /Users/avinash/PhpstormProjects/slider/venv
```

### Issue: Virtual environment not found

```bash
# Recreate virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
venv/bin/pip install -r requirements.txt
```

### Issue: Import errors or missing packages

```bash
# Activate venv
source venv/bin/activate

# Reinstall all requirements
venv/bin/pip install --upgrade pip
venv/bin/pip install -r requirements.txt

# Run test
venv/bin/python test_installation.py
```

---

## 📱 Dashboard Overview

Once you open http://localhost:8000, you'll see:

### Top Section
- **Mode Badge**: Shows "PAPER" (safe) or "LIVE" (risky)
- **System Status**: Active/Stopped indicator

### Statistics Cards
- **Today's P&L**: Current profit/loss
- **Total Trades**: Number of trades executed
- **Win Rate**: Success percentage
- **System Status**: Health indicator

### Action Buttons
- **Execute Trade**: Run one trading cycle
- **Monitor Trades**: Check open positions
- **Refresh Data**: Update all stats
- **Emergency Stop**: Halt all trading

### Trade History Table
Shows recent trades with:
- Symbol and strike
- Entry/exit prices
- P&L
- Status (open/closed)
- Timestamps

---

## 📚 Next Steps

### Daily Usage Routine

**Morning (Before Market Opens)**:
```bash
cd /Users/avinash/PhpstormProjects/slider
source venv/bin/activate
docker-compose up -d postgres
venv/bin/python -m uvicorn app.main:app --reload
```

**During Market Hours**:
- Monitor dashboard: http://localhost:8000
- Execute trades manually or run automated script
- Check logs: `tail -f logs/trading_system.log`

**Evening (After Market Close)**:
```bash
# Check today's performance
curl http://localhost:8000/api/stats/today | python -m json.tool

# Stop server (Ctrl+C)
# Stop database
docker-compose down

# Deactivate
deactivate
```

### Learning & Optimization

1. **Run for 1 week**: Get familiar with the system
2. **Review trades daily**: Understand AI decisions
3. **Adjust parameters**: Optimize in `.env`
4. **Test scenarios**: Try different configurations
5. **Read documentation**: Explore all features

---

## 🔗 Related Documentation

- **[START_HERE.md](START_HERE.md)** - Complete getting started guide
- **[FINAL_SUMMARY.md](FINAL_SUMMARY.md)** - Project summary
- **[README.md](README.md)** - Full documentation
- **[INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md)** - Setup details
- **[docs/RISK_DISCLAIMER.md](docs/RISK_DISCLAIMER.md)** - Safety information

---

## 🆘 Getting Help

### Built-in Help

```bash
# API documentation (when server running)
Open: http://localhost:8000/docs

# Test system
venv/bin/python test_installation.py

# Check logs
tail -f logs/trading_system.log
```

### Documentation

All guides are in the project folder:
- Quick reference: This file
- Complete guide: README.md
- Setup help: INSTALLATION_GUIDE.md
- API reference: http://localhost:8000/docs (when running)

---

## ✅ Success Checklist

Before you start, verify:

- [ ] Virtual environment activated (`(venv)` in prompt)
- [ ] Database running (`docker-compose ps` or `brew services list`)
- [ ] No errors in test (`venv/bin/python test_installation.py`)
- [ ] `.env` file exists and configured
- [ ] Port 8000 is free (`lsof -i:8000` shows nothing)

After starting, verify:

- [ ] Server shows "Application startup complete"
- [ ] Dashboard loads at http://localhost:8000
- [ ] Health check returns "healthy"
- [ ] Can execute test trade (may succeed or skip based on conditions)

---

## 🎯 Quick Command Reference

```bash
# Navigate to project
cd /Users/avinash/PhpstormProjects/slider

# Activate venv
source venv/bin/activate

# Start database
docker-compose up -d postgres

# Test installation
venv/bin/python test_installation.py

# Start server
venv/bin/python -m uvicorn app.main:app --reload

# Run automated trading
venv/bin/python scripts/start_paper.py

# Stop database
docker-compose down

# Deactivate venv
deactivate

# View logs
tail -f logs/trading_system.log

# Test API
curl http://localhost:8000/api/health
curl -X POST http://localhost:8000/api/trading/execute
curl http://localhost:8000/api/trades?limit=5
curl http://localhost:8000/api/stats/today
```

---

## 🎉 You're Ready!

Just follow the **Quick Start** section at the top, and you'll be trading in minutes!

**Remember**:
- ✅ Paper trading is completely safe
- ✅ No real money at risk
- ✅ Perfect for learning
- ✅ Experiment freely!

**Happy Trading! 🚀📊🤖**

---

**Last Updated**: January 17, 2026  
**Status**: ✅ Tested & Working  
**Mode**: 📝 Paper Trading (Safe)  
**Ready**: 🎯 100%
