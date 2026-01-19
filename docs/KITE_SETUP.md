# Zerodha Kite Connect Setup Guide

This guide walks you through setting up Zerodha Kite Connect API for the auto trading system.

## Prerequisites

- Active Zerodha trading account
- Basic understanding of APIs

## Step 1: Create Kite Connect App

### 1.1 Visit Kite Connect

Go to [https://developers.kite.trade/](https://developers.kite.trade/)

### 1.2 Sign In

Sign in with your Zerodha credentials

### 1.3 Create New App

1. Click on "Create new app"
2. Fill in the details:
   - **App name**: AutoTrader (or your choice)
   - **App type**: Connect
   - **Redirect URL**: `http://127.0.0.1` (for local development)
   - **Description**: AI-driven auto trading system
   - **Publisher details**: Your details

3. Click "Create"

### 1.4 Note Your Credentials

After creation, you'll see:
- **API Key**: Your app's API key
- **API Secret**: Your app's secret (click to reveal)

**IMPORTANT**: Keep these credentials secure and never share them.

## Step 2: Generate Access Token

Kite Connect uses OAuth2 for authentication. Access tokens are valid for 24 hours.

### 2.1 Generate Request Token

1. Open this URL in browser (replace YOUR_API_KEY):

```
https://kite.zerodha.com/connect/login?api_key=YOUR_API_KEY&v=3
```

2. Log in with your Zerodha credentials
3. Authorize the app
4. You'll be redirected to: `http://127.0.0.1/?request_token=XXXXXXXX&action=login&status=success`
5. Copy the `request_token` from the URL

### 2.2 Exchange Request Token for Access Token

Use this Python script:

```python
from kiteconnect import KiteConnect

api_key = "your_api_key"
api_secret = "your_api_secret"
request_token = "request_token_from_url"

kite = KiteConnect(api_key=api_key)

# Generate access token
data = kite.generate_session(request_token, api_secret=api_secret)
access_token = data["access_token"]

print(f"Access Token: {access_token}")

# Set access token for use
kite.set_access_token(access_token)

# Test the connection
profile = kite.profile()
print(f"Profile: {profile}")
```

### 2.3 Save Access Token

Add to your `.env` file:

```bash
KITE_API_KEY=your_api_key
KITE_API_SECRET=your_api_secret
KITE_ACCESS_TOKEN=your_access_token
KITE_USER_ID=your_user_id
```

## Step 3: Test the Connection

### 3.1 Basic Test Script

```python
from kiteconnect import KiteConnect

api_key = "your_api_key"
access_token = "your_access_token"

kite = KiteConnect(api_key=api_key)
kite.set_access_token(access_token)

# Test 1: Get profile
print("Testing profile...")
profile = kite.profile()
print(f"✓ User: {profile['user_name']}")

# Test 2: Get margins
print("\nTesting margins...")
margins = kite.margins()
print(f"✓ Available funds: ₹{margins['equity']['available']['live_balance']}")

# Test 3: Get LTP
print("\nTesting LTP...")
ltp = kite.ltp(["NSE:NIFTY BANK"])
print(f"✓ Bank Nifty LTP: {ltp['NSE:NIFTY BANK']['last_price']}")

print("\n✓ All tests passed! Kite Connect is working.")
```

### 3.2 Run the Test

```bash
python test_kite.py
```

If all tests pass, your setup is complete!

## Step 4: Access Token Management

### Daily Token Refresh

Access tokens expire every day. You need to refresh them daily.

#### Option A: Manual Refresh (Development)

Repeat Step 2.1 and 2.2 every day and update `.env`

#### Option B: Automated Refresh (Production)

Create a token refresh script:

```python
# scripts/refresh_token.py
import os
from kiteconnect import KiteConnect
from cryptography.fernet import Fernet

def refresh_access_token():
    """Refresh Kite access token"""
    api_key = os.getenv("KITE_API_KEY")
    api_secret = os.getenv("KITE_API_SECRET")
    
    # Get request token manually or via automation
    request_token = input("Enter request token: ")
    
    kite = KiteConnect(api_key=api_key)
    data = kite.generate_session(request_token, api_secret=api_secret)
    
    access_token = data["access_token"]
    
    # Save encrypted token
    # ... encryption logic ...
    
    print(f"New access token: {access_token}")
    print("Update your .env file with this token")

if __name__ == "__main__":
    refresh_access_token()
```

#### Option C: Interactive Login (Recommended)

For production, consider implementing:
1. Web-based OAuth flow
2. Automatic token refresh before market open
3. Token storage in encrypted database

## Step 5: Paper Trading vs Live Trading

### Paper Trading (Safe)

```bash
TRADING_MODE=paper
LIVE_TRADING_ENABLED=false
```

In paper mode:
- No real API calls to place orders
- Simulated order execution
- Safe for testing

### Live Trading (Risk)

```bash
TRADING_MODE=live
LIVE_TRADING_ENABLED=true
```

In live mode:
- Real API calls
- Real money at risk
- Requires valid Kite credentials

## Important Notes

### 1. Rate Limits

Kite Connect has rate limits:
- **Order placement**: 10 orders per second
- **Quote calls**: 1 request per second
- **Historical data**: 3 requests per second

The system respects these limits automatically.

### 2. Trading Hours

Kite API is available only during market hours:
- **Pre-market**: 9:00 AM - 9:15 AM
- **Market hours**: 9:15 AM - 3:30 PM
- **Post-market**: 3:30 PM - 4:00 PM

### 3. Instrument Tokens

For options trading, you need instrument tokens:

```python
# Get instruments for NFO (F&O segment)
instruments = kite.instruments("NFO")

# Filter for Bank Nifty
banknifty_options = [
    inst for inst in instruments 
    if inst['name'] == 'BANKNIFTY' and inst['instrument_type'] in ['CE', 'PE']
]
```

### 4. Margin Requirements

Always check margin before placing orders:

```python
# Check margins
margins = kite.margins()
available = margins['equity']['available']['live_balance']

# Check order margins
basket = [{
    "exchange": "NFO",
    "tradingsymbol": "BANKNIFTY24125045000CE",
    "transaction_type": "BUY",
    "variety": "regular",
    "product": "MIS",
    "order_type": "MARKET",
    "quantity": 15
}]

margins_required = kite.order_margins(basket)
print(f"Margin required: ₹{margins_required[0]['total']}")
```

### 5. WebSocket for Live Data

For real-time prices, use WebSocket:

```python
from kiteconnect import KiteTicker

kws = KiteTicker(api_key, access_token)

def on_ticks(ws, ticks):
    print("Ticks:", ticks)

kws.on_ticks = on_ticks
kws.connect(threaded=True)
kws.subscribe([instrument_token])
```

## Troubleshooting

### Error: "Invalid API Key"

- Verify API key is correct
- Check if app is approved by Zerodha

### Error: "Token is invalid or has expired"

- Access token expired (valid for 24 hours)
- Generate new access token (Step 2)

### Error: "Insufficient funds"

- Check available margin
- Reduce position size
- Ensure funds are available in your trading account

### Error: "Too many requests"

- Rate limit exceeded
- Implement request throttling
- The system has built-in rate limiting

## Security Best Practices

1. **Never commit credentials** to version control
2. **Use environment variables** for sensitive data
3. **Encrypt stored tokens** in database
4. **Rotate credentials** regularly
5. **Monitor API usage** for suspicious activity
6. **Use IP whitelisting** if available
7. **Enable 2FA** on Zerodha account

## Additional Resources

- [Kite Connect Documentation](https://kite.trade/docs/connect/v3/)
- [Kite Connect Python SDK](https://github.com/zerodhatech/pykiteconnect)
- [Zerodha Trading FAQs](https://zerodha.com/z-connect/traders-zone)
- [API Support Forum](https://kite.trade/forum/)

## Support

For Kite Connect issues:
- Email: kiteconnect@zerodha.com
- Forum: https://kite.trade/forum/
- Phone: +91 80 4040 2020

---

**Remember**: Always test in paper mode first! 📝
