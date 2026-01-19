# 🗑️ Database Cleanup Guide

## Overview

Use the cleanup utility to clear trading data and start fresh.

---

## 🚀 Quick Clear All Data

```bash
venv/bin/python scripts/clear_all_data.py
```

Then choose:
- **Option 1**: Clear ALL data (trades + stats + logs)
- **Option 2**: Clear trades only
- **Option 3**: Reset daily statistics only
- **Option 4**: Exit

---

## 📋 What Gets Cleared

### Option 1: Clear ALL Data
**Deletes:**
- ✓ All trades (open and closed)
- ✓ All daily statistics
- ✓ All system logs

**Keeps:**
- ✓ User accounts
- ✓ User settings
- ✓ Configuration

### Option 2: Clear Trades Only
**Deletes:**
- ✓ All trades (open and closed)

**Keeps:**
- ✓ User accounts
- ✓ Daily statistics
- ✓ System logs
- ✓ Configuration

### Option 3: Reset Daily Stats
**Deletes:**
- ✓ Daily profit/loss records
- ✓ Trade counts
- ✓ Win/loss statistics

**Keeps:**
- ✓ User accounts
- ✓ Trades (historical data)
- ✓ System logs
- ✓ Configuration

---

## ⚠️ Important Notes

1. **No Undo**: Data deletion is permanent!
2. **Confirmation Required**: You must type "yes" to confirm
3. **Server Running**: Script works even if server is running
4. **Users Safe**: User accounts are never deleted

---

## 🎯 Common Use Cases

### Starting Fresh Trading
```bash
# Clear everything and start from zero
venv/bin/python scripts/clear_all_data.py
# Choose: 1 (Clear ALL data)
```

### Testing Strategies
```bash
# Clear trades but keep historical stats
venv/bin/python scripts/clear_all_data.py
# Choose: 2 (Clear trades only)
```

### New Trading Day
```bash
# Reset daily P&L counters
venv/bin/python scripts/clear_all_data.py
# Choose: 3 (Reset daily stats)
```

---

## 📊 Current Status (After Last Clear)

```
Deleted:
  ✓ 3 trades
  ✓ 1 daily stats records
  ✓ 0 log entries

Database Status: CLEAN ✅
Ready for: FRESH TRADING 🚀
```

---

## 🔄 After Clearing Data

### Dashboard Will Show:
- Today's P&L: ₹0.00
- Total Trades: 0
- Win Rate: 0.0%
- No open positions
- Clean trade history

### You Can:
- ✅ Start trading immediately
- ✅ Execute new trades
- ✅ Test strategies
- ✅ Paper trade safely

---

## 🛡️ Safety Features

1. **Confirmation Required**: Must type "yes" to proceed
2. **Shows Count**: Displays how many records will be deleted
3. **Users Protected**: User accounts never deleted
4. **Transaction Safe**: Uses database transactions
5. **Error Handling**: Rolls back on errors

---

## 💡 Pro Tips

### Before Production
```bash
# Clear all test data
venv/bin/python scripts/clear_all_data.py  # Option 1
```

### After Testing
```bash
# Keep stats, clear trades
venv/bin/python scripts/clear_all_data.py  # Option 2
```

### Daily Reset
```bash
# Reset daily counters
venv/bin/python scripts/clear_all_data.py  # Option 3
```

---

## 🆘 Troubleshooting

### Script Won't Run
```bash
# Make executable
chmod +x scripts/clear_all_data.py

# Run with python
venv/bin/python scripts/clear_all_data.py
```

### Database Locked
```bash
# Stop server first
# Press Ctrl+C in server terminal
# Then run cleanup script
```

### Permission Denied
```bash
# Check database is accessible
docker-compose ps  # Should show postgres running
```

---

## 📝 Quick Reference

| Want to... | Command | Option |
|------------|---------|--------|
| **Clear everything** | `venv/bin/python scripts/clear_all_data.py` | 1 |
| **Clear trades only** | `venv/bin/python scripts/clear_all_data.py` | 2 |
| **Reset daily stats** | `venv/bin/python scripts/clear_all_data.py` | 3 |

---

## ✅ Database Now Clean!

Your database has been cleared and is ready for fresh trading! 🎉

**Next Steps:**
1. Open dashboard: http://localhost:8000
2. Click "Execute Trade" to start
3. System will look for BUY opportunities
4. Follow proper BUY → HOLD → SELL cycle

---

**Happy Trading!** 🚀📊
