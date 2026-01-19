# 🤖 Automated Trading Scheduler

## Overview

The system now **automatically checks for trading opportunities every 5 minutes**!

---

## 🎯 How It Works

### Automated Cycle (Every 5 Minutes):

```
⏰ Timer Triggers
     ↓
Check Trading Hours (9:20 AM - 3:15 PM)
     ↓
     ├─ Outside hours? → Skip, wait for next cycle
     └─ During hours? → Continue
           ↓
     Check for Open Positions
           ↓
           ├─ Have Position?
           │    ↓
           │    Monitor for EXIT (SELL)
           │    ├─ Stop Loss hit? → SELL
           │    ├─ Target hit? → SELL
           │    └─ AI says SELL? → SELL
           │
           └─ No Position?
                ↓
                Look for ENTRY (BUY)
                ├─ AI says BUY? → BUY
                └─ AI says HOLD? → Wait
     ↓
Wait 5 Minutes → Repeat
```

---

## ⚙️ Configuration

### In `.env` File:

```bash
# Enable/Disable Auto Trading
ENABLE_AUTO_TRADING=true

# Check interval in minutes
AUTO_TRADING_INTERVAL_MINUTES=5
```

### Options:

| Setting | Value | Description |
|---------|-------|-------------|
| `ENABLE_AUTO_TRADING` | `true` | Scheduler runs automatically |
| `ENABLE_AUTO_TRADING` | `false` | Manual mode only (click buttons) |
| `AUTO_TRADING_INTERVAL_MINUTES` | `1-60` | How often to check (minutes) |

---

## 🚀 Starting the System

### Automatic Start (Default)

When you start the server, the scheduler starts automatically:

```bash
venv/bin/python -m uvicorn app.main:app --reload
```

You'll see:

```
============================================================
Starting AI-Driven Auto Trading System
Mode: PAPER
Live Trading: DISABLED
Auto Trading: ENABLED  ← Scheduler enabled!
============================================================
Database initialized successfully
✅ Auto-trading scheduler started (every 5 minutes)

🤖 STARTING AUTOMATED TRADING SCHEDULER
============================================================
Interval: Every 5 minute(s)
Trading Hours: 09:20:00 - 15:15:00
User ID: 1
Mode: PAPER
============================================================

✅ Scheduler started - next check in 5 minute(s)
```

---

## 📊 What Happens Every 5 Minutes

### During Trading Hours (9:20 AM - 3:15 PM):

```
============================================================
⏰ SCHEDULED TRADING CHECK - 10:25:00
============================================================

📊 Monitoring 1 open position(s) for exit signals...
   - BANKNIFTY 45000CE BUY
     Entry: ₹250.00, Current P&L: ₹600.00
     
📈 All positions continue - no exit signals yet
============================================================
```

OR if no position:

```
============================================================
⏰ SCHEDULED TRADING CHECK - 10:30:00
============================================================

🔍 No open positions - looking for BUY opportunity...
✅ Trade executed! Trade ID: 1
============================================================
```

### Outside Trading Hours:

```
⏰ Outside trading hours (08:30:00)
```

---

## 🎮 Manual Control

You can also control the scheduler via API:

### Check Scheduler Status:
```bash
curl http://localhost:8000/api/system/scheduler/status | python -m json.tool
```

**Response**:
```json
{
  "success": true,
  "scheduler": {
    "running": true,
    "interval_minutes": 5,
    "next_run": "2026-01-19T10:30:00",
    "user_id": 1,
    "mode": "paper"
  },
  "enabled": true,
  "interval_minutes": 5
}
```

### Start Scheduler Manually:
```bash
curl -X POST http://localhost:8000/api/system/scheduler/start | python -m json.tool
```

### Stop Scheduler:
```bash
curl -X POST http://localhost:8000/api/system/scheduler/stop | python -m json.tool
```

---

## 🔄 Auto vs Manual Mode

### Auto Mode (Recommended)
**Setting**: `ENABLE_AUTO_TRADING=true`

✅ System checks every 5 minutes automatically  
✅ No need to click buttons  
✅ Never miss opportunities  
✅ Works 24/7 (during trading hours)  
✅ You can still use manual buttons

### Manual Mode
**Setting**: `ENABLE_AUTO_TRADING=false`

❌ Must click "Execute Trade" manually  
❌ Must click "Monitor Trades" manually  
❌ Can miss opportunities  
✅ Full control over when to trade  
✅ Good for learning/testing

---

## 📈 Complete Example Day

### 9:00 AM - Before Market Open
```
⏰ Outside trading hours (09:00:00)
(Scheduler waits)
```

### 9:25 AM - Market Open
```
⏰ SCHEDULED TRADING CHECK - 09:25:00
🔍 No open positions - looking for BUY opportunity...
⏸️  No trade: AI recommended HOLD (stage: signal_validation)
```

### 9:30 AM - Good Entry Found
```
⏰ SCHEDULED TRADING CHECK - 09:30:00
🔍 No open positions - looking for BUY opportunity...
✅ Trade executed! Trade ID: 1
   - BANKNIFTY 45000CE BUY
   - Entry: ₹250.00
   - Quantity: 4 lots
```

### 9:35 AM - 2:55 PM - Monitoring
```
⏰ SCHEDULED TRADING CHECK - 09:35:00
📊 Monitoring 1 open position(s)...
📈 All positions continue - no exit signals yet

(Repeats every 5 minutes)
```

### 3:00 PM - Target Hit
```
⏰ SCHEDULED TRADING CHECK - 15:00:00
📊 Monitoring 1 open position(s)...
✅ Closed 1 position(s)
   - BANKNIFTY 45000CE
   - Exit: ₹275.00
   - P&L: +₹1,500.00
```

### 3:05 PM - Looking for Next Entry
```
⏰ SCHEDULED TRADING CHECK - 15:05:00
🔍 No open positions - looking for BUY opportunity...
⏸️  No trade: AI recommended HOLD
```

### 3:20 PM - After Market Close
```
⏰ Outside trading hours (15:20:00)
(Scheduler waits until next day)
```

---

## 🛡️ Safety Features

### 1. Trading Hours Check
- Only trades during 9:20 AM - 3:15 PM IST
- Skips checks outside hours
- No accidental after-hours trading

### 2. Position Awareness
- Checks for existing positions first
- Won't open new position if one exists
- Monitors existing positions for exit

### 3. Risk Management
- All risk limits still apply
- Stop loss/target still enforced
- Daily limits still checked
- AI confidence thresholds still used

### 4. Single Instance
- Only one check runs at a time
- No overlapping executions
- Thread-safe operations

### 5. Error Handling
- Continues on errors
- Logs all issues
- Doesn't crash on failures

---

## ⚙️ Advanced Configuration

### Change Check Interval

**5 Minutes** (Default - Recommended):
```bash
AUTO_TRADING_INTERVAL_MINUTES=5
```

**1 Minute** (Aggressive):
```bash
AUTO_TRADING_INTERVAL_MINUTES=1
```

**15 Minutes** (Conservative):
```bash
AUTO_TRADING_INTERVAL_MINUTES=15
```

**30 Minutes** (Very Conservative):
```bash
AUTO_TRADING_INTERVAL_MINUTES=30
```

### Disable Auto Trading

Temporarily disable without removing settings:
```bash
ENABLE_AUTO_TRADING=false
```

Then restart server. You can still trade manually!

---

## 📊 Dashboard Integration

The dashboard still works exactly the same:

### Manual Buttons Still Work:
- ✅ **Execute Trade**: Force immediate check
- ✅ **Monitor Trades**: Force immediate monitor
- ✅ **Refresh Data**: Update dashboard
- ✅ **Emergency Stop**: Stop all trading

### Scheduler Status (New):
Soon to be added to dashboard:
- Show if scheduler is running
- Show next check time
- Show last check result
- Start/Stop buttons

---

## 🆘 Troubleshooting

### Scheduler Not Starting

**Check logs**:
```bash
# Look for scheduler messages in terminal
```

**Verify settings**:
```bash
grep ENABLE_AUTO_TRADING .env
grep AUTO_TRADING_INTERVAL .env
```

**Restart server**:
```bash
# Press Ctrl+C
venv/bin/python -m uvicorn app.main:app --reload
```

### Scheduler Running But No Trades

**Reasons**:
1. ⏰ Outside trading hours
2. ⏸️ AI recommends HOLD
3. ❌ Signal validation failed
4. 🔒 Already have open position
5. 🛑 Risk limits reached

**Check logs** for exact reason!

### Too Many Trades

**Solution**: Increase interval
```bash
AUTO_TRADING_INTERVAL_MINUTES=15  # Check every 15 min
```

### Want Manual Control

**Solution**: Disable auto trading
```bash
ENABLE_AUTO_TRADING=false
```

---

## 💡 Best Practices

### For Paper Trading (Testing):
```bash
ENABLE_AUTO_TRADING=true
AUTO_TRADING_INTERVAL_MINUTES=5
```
Test the system, see how it behaves!

### For Live Trading (Production):
```bash
ENABLE_AUTO_TRADING=true
AUTO_TRADING_INTERVAL_MINUTES=5   # Or 10-15 for safety
```
Monitor closely for first few days!

### For Learning:
```bash
ENABLE_AUTO_TRADING=false
```
Trade manually to understand the system!

---

## 📝 Quick Reference

| Want to... | Setting | Value |
|------------|---------|-------|
| **Enable auto trading** | `ENABLE_AUTO_TRADING` | `true` |
| **Disable auto trading** | `ENABLE_AUTO_TRADING` | `false` |
| **Check every 5 min** | `AUTO_TRADING_INTERVAL_MINUTES` | `5` |
| **Check every 15 min** | `AUTO_TRADING_INTERVAL_MINUTES` | `15` |
| **Check status** | API | `GET /api/system/scheduler/status` |
| **Start manually** | API | `POST /api/system/scheduler/start` |
| **Stop manually** | API | `POST /api/system/scheduler/stop` |

---

## ✅ Current Setup

After restart, your system will:

1. ✅ Auto-check every **5 minutes**
2. ✅ Look for **BUY** when no position
3. ✅ Monitor for **SELL** when have position
4. ✅ Only trade during **market hours**
5. ✅ Follow all **risk rules**
6. ✅ Log everything to **console**

---

## 🎉 You're All Set!

**The system now trades automatically!**

Just:
1. Start the server
2. Let it run
3. Watch the logs
4. Check dashboard periodically
5. Relax! 😎

**The bot will handle the rest!** 🤖📊

---

**See logs for real-time updates of what the scheduler is doing!**
