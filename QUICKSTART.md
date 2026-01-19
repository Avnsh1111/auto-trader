# 🚀 Quick Start Guide

Get up and running with the AI Auto Trading System in 10 minutes!

## Prerequisites Checklist

- [ ] Python 3.11+ installed
- [ ] PostgreSQL installed (or Docker)
- [ ] Zerodha Kite Connect API credentials
- [ ] OpenAI API key
- [ ] Basic understanding of trading and APIs

## Step-by-Step Setup

### 1. Clone and Setup Environment (2 minutes)

```bash
# Clone repository
git clone <repo-url>
cd slider

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Database (2 minutes)

**Option A: Using Docker (Easiest)**

```bash
docker-compose up -d postgres
```

**Option B: Local PostgreSQL**

```bash
# Create database
psql -U postgres
CREATE DATABASE auto_trader;
CREATE USER trader WITH PASSWORD 'password';
GRANT ALL PRIVILEGES ON DATABASE auto_trader TO trader;
\q
```

### 3. Setup Environment Variables (3 minutes)

```bash
# Copy template
cp .env.example .env

# Edit with your credentials
nano .env
```

**Minimum required settings:**

```bash
# Trading Mode (IMPORTANT: Start with paper!)
TRADING_MODE=paper
LIVE_TRADING_ENABLED=false

# Zerodha Kite
KITE_API_KEY=your_kite_api_key
KITE_API_SECRET=your_kite_api_secret
KITE_ACCESS_TOKEN=your_access_token

# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Database
DATABASE_URL=postgresql+asyncpg://trader:password@localhost:5432/auto_trader
```

**Don't have API keys?** See [docs/KITE_SETUP.md](docs/KITE_SETUP.md) for Kite setup.

### 4. Initialize Database (1 minute)

```bash
# Start the server (this creates tables automatically)
python -m uvicorn app.main:app --reload
```

Wait for: `Database initialized successfully`

### 5. Verify Setup (1 minute)

Open browser: [http://localhost:8000](http://localhost:8000)

You should see the dashboard!

Try the health check: [http://localhost:8000/api/health](http://localhost:8000/api/health)

### 6. Execute Your First Trade (1 minute)

**Option A: Via Dashboard**

1. Click "Execute Trade" button
2. Check "Recent Trades" table for results

**Option B: Via API**

```bash
curl -X POST http://localhost:8000/api/trading/execute
```

**Option C: Via Automated Script**

```bash
python scripts/start_paper.py
```

This runs continuous trading cycles on a schedule.

## Verify Everything Works

### Check System Status

```bash
curl http://localhost:8000/api/system/status | jq
```

Expected output:
```json
{
  "mode": "paper",
  "live_trading_enabled": false,
  "trading_time": true,
  "kite_connected": true
}
```

### View Today's Stats

```bash
curl http://localhost:8000/api/stats/today | jq
```

### View Recent Trades

```bash
curl http://localhost:8000/api/trades?limit=10 | jq
```

## Understanding Your First Trade

A successful trade execution returns:

```json
{
  "success": true,
  "trade_id": 1,
  "signal": {
    "action": "BUY",
    "confidence": 0.85,
    "risk_level": "LOW",
    "reason": "Strong bullish indicators..."
  },
  "trade_details": {
    "symbol": "BANKNIFTY",
    "strike": 45100,
    "entry_price": 250.5,
    "quantity": 2
  }
}
```

## Next Steps

### 1. Monitor Trades

```bash
# Check open trades
curl -X POST http://localhost:8000/api/trading/monitor
```

### 2. Review Dashboard

Visit [http://localhost:8000](http://localhost:8000) to see:
- Real-time P&L
- Trade history
- System status
- Risk metrics

### 3. Customize Configuration

Edit `.env` to adjust:
- Budget per trade
- Risk limits
- AI confidence threshold
- Trading hours

### 4. Run Tests

```bash
pytest tests/ -v
```

### 5. Read Documentation

- [README.md](README.md) - Full documentation
- [docs/KITE_SETUP.md](docs/KITE_SETUP.md) - Kite Connect setup
- [docs/RISK_DISCLAIMER.md](docs/RISK_DISCLAIMER.md) - Important risks
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Production deployment

## Common Issues

### Issue: Database connection failed

**Solution:**
```bash
# Check PostgreSQL is running
docker-compose ps  # If using Docker
# or
sudo systemctl status postgresql  # If local
```

### Issue: Kite client not connected

**Solution:**
- Verify API key and secret are correct
- Ensure access token is valid (they expire daily!)
- See [docs/KITE_SETUP.md](docs/KITE_SETUP.md) for token generation

### Issue: No trades executing

**Possible reasons:**
1. Outside trading hours (9:20 AM - 3:15 PM IST)
2. In no-trade zone (9:15-9:30 AM, after 3:15 PM)
3. AI confidence below threshold
4. Daily limits reached
5. Risk checks failing

**Check logs:**
```bash
tail -f logs/trading_system.log
```

### Issue: ChatGPT API errors

**Solution:**
- Verify OpenAI API key is correct
- Check you have API credits
- Ensure model name is correct (gpt-4-turbo-preview)

## Configuration Examples

### Conservative Trading

```bash
# .env
MAX_DAILY_LOSS=2000
MAX_TRADES_PER_DAY=5
AI_CONFIDENCE_THRESHOLD=0.8
ACCEPTABLE_RISK_LEVELS=LOW
```

### Aggressive Trading

```bash
# .env
MAX_DAILY_LOSS=5000
MAX_TRADES_PER_DAY=15
AI_CONFIDENCE_THRESHOLD=0.6
ACCEPTABLE_RISK_LEVELS=LOW,MEDIUM,HIGH
```

### Budget-Constrained

```bash
# .env
USER_BUDGET=25000
MAX_LOSS_PER_TRADE=500
STRIKE_SELECTION=OTM1  # Cheaper options
```

## Testing Different Scenarios

### Test 1: Execute Single Trade

```bash
curl -X POST http://localhost:8000/api/trading/execute | jq
```

### Test 2: Monitor Open Positions

```bash
curl -X POST http://localhost:8000/api/trading/monitor | jq
```

### Test 3: Manual Trade Close

```bash
# Get trade ID from trades list
curl http://localhost:8000/api/trades?limit=1 | jq

# Close specific trade
curl -X POST http://localhost:8000/api/trading/close/1 | jq
```

### Test 4: Emergency Stop

```bash
curl -X POST http://localhost:8000/api/emergency/stop | jq
```

## Paper Trading Best Practices

1. **Run for 2+ weeks** before considering live trading
2. **Review all trades** to understand AI decisions
3. **Test different configurations** to find optimal settings
4. **Monitor daily** to catch issues early
5. **Check logs regularly** for errors or warnings
6. **Verify risk limits** work as expected

## Sample Daily Routine

### Morning (Before Market Open)

```bash
# 1. Check system status
curl http://localhost:8000/api/system/status | jq

# 2. Review yesterday's trades
curl http://localhost:8000/api/stats/daily?days=1 | jq

# 3. Start automated trading
python scripts/start_paper.py
```

### During Market Hours

- Monitor dashboard: http://localhost:8000
- Check for alerts
- Review trade executions

### Evening (After Market Close)

```bash
# 1. Stop automated trading (Ctrl+C)

# 2. Review day's performance
curl http://localhost:8000/api/stats/today | jq

# 3. Check logs for issues
grep "ERROR" logs/trading_system.log

# 4. Backup database (optional)
pg_dump -U trader auto_trader > backup_$(date +%Y%m%d).sql
```

## Getting Help

1. **Check documentation** in `/docs` folder
2. **Review API docs** at http://localhost:8000/docs
3. **Check logs** in `logs/trading_system.log`
4. **Open GitHub issue** for bugs or questions

## Important Reminders

⚠️ **This is paper trading with NO REAL MONEY**

✅ **Safe to experiment and learn**

📊 **All trades are simulated**

🎓 **Perfect for testing strategies**

❌ **DO NOT enable live trading until thoroughly tested**

---

## Ready for More?

Once comfortable with paper trading:

1. Read [docs/RISK_DISCLAIMER.md](docs/RISK_DISCLAIMER.md)
2. Study [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for production setup
3. Review [docs/CHATGPT_PROMPT.md](docs/CHATGPT_PROMPT.md) to optimize AI
4. Consider professional advice before live trading

---

**Happy Paper Trading! 📝**

Remember: The goal is to learn and test, not to rush into live trading.
