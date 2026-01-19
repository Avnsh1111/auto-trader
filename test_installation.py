#!/usr/bin/env python3
"""
Installation and System Test Script
Run this to verify everything is working correctly
"""

import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all critical imports"""
    print("Testing imports...")
    errors = []
    
    try:
        import fastapi
        print("✓ FastAPI imported")
    except Exception as e:
        errors.append(f"FastAPI: {e}")
    
    try:
        import uvicorn
        print("✓ Uvicorn imported")
    except Exception as e:
        errors.append(f"Uvicorn: {e}")
    
    try:
        import sqlalchemy
        print("✓ SQLAlchemy imported")
    except Exception as e:
        errors.append(f"SQLAlchemy: {e}")
    
    try:
        import pydantic
        print("✓ Pydantic imported")
    except Exception as e:
        errors.append(f"Pydantic: {e}")
    
    try:
        import pandas
        print("✓ Pandas imported")
    except Exception as e:
        errors.append(f"Pandas: {e}")
    
    try:
        import numpy
        print("✓ NumPy imported")
    except Exception as e:
        errors.append(f"NumPy: {e}")
    
    try:
        from openai import OpenAI
        print("✓ OpenAI imported")
    except Exception as e:
        errors.append(f"OpenAI: {e}")
    
    try:
        from kiteconnect import KiteConnect
        print("✓ KiteConnect imported")
    except Exception as e:
        errors.append(f"KiteConnect: {e}")
    
    return errors


def test_app_imports():
    """Test application imports"""
    print("\nTesting application imports...")
    errors = []
    
    try:
        from app.config import settings
        print("✓ Settings imported")
        print(f"  - Trading mode: {settings.trading_mode}")
        print(f"  - Live trading: {settings.live_trading_enabled}")
    except Exception as e:
        errors.append(f"Settings: {e}")
        return errors  # Can't continue without settings
    
    try:
        from app.models import User, Trade, DailyStats, Log
        print("✓ Models imported")
    except Exception as e:
        errors.append(f"Models: {e}")
    
    try:
        from app.database import engine
        print("✓ Database module imported")
    except Exception as e:
        errors.append(f"Database: {e}")
    
    try:
        from app.core.kite_client import kite_client
        print("✓ Kite client imported")
        print(f"  - Connected: {kite_client.is_connected}")
    except Exception as e:
        errors.append(f"Kite client: {e}")
    
    try:
        from app.core.ai_engine import ai_engine
        print("✓ AI engine imported")
        print(f"  - OpenAI client initialized: {ai_engine.client is not None}")
    except Exception as e:
        errors.append(f"AI engine: {e}")
    
    try:
        from app.core.strategy import strategy_engine
        print("✓ Strategy engine imported")
    except Exception as e:
        errors.append(f"Strategy engine: {e}")
    
    try:
        from app.core.risk_manager import risk_manager
        print("✓ Risk manager imported")
    except Exception as e:
        errors.append(f"Risk manager: {e}")
    
    try:
        from app.core.order_manager import order_manager
        print("✓ Order manager imported")
    except Exception as e:
        errors.append(f"Order manager: {e}")
    
    try:
        from app.services.trading_service import trading_service
        print("✓ Trading service imported")
    except Exception as e:
        errors.append(f"Trading service: {e}")
    
    try:
        from app.api.routes import router
        print("✓ API routes imported")
    except Exception as e:
        errors.append(f"API routes: {e}")
    
    try:
        from app.main import app
        print("✓ FastAPI app imported")
    except Exception as e:
        errors.append(f"FastAPI app: {e}")
    
    return errors


def test_calculations():
    """Test basic calculations"""
    print("\nTesting calculations...")
    errors = []
    
    try:
        import pandas as pd
        import numpy as np
        
        # Test dataframe creation
        df = pd.DataFrame({
            'close': [100, 102, 101, 103, 105],
            'high': [102, 104, 103, 105, 107],
            'low': [98, 100, 99, 101, 103],
            'volume': [1000, 1100, 1200, 1300, 1400]
        })
        
        # Test EMA calculation
        ema = df['close'].ewm(span=3, adjust=False).mean()
        print(f"✓ EMA calculation works: last value = {ema.iloc[-1]:.2f}")
        
        # Test RSI calculation (simplified)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=3).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=3).mean()
        print("✓ RSI calculation works")
        
    except Exception as e:
        errors.append(f"Calculations: {e}")
    
    return errors


def test_configuration():
    """Test configuration"""
    print("\nTesting configuration...")
    errors = []
    
    try:
        from app.config import settings
        
        # Check critical settings
        checks = [
            ("trading_mode", settings.trading_mode in ["paper", "live"]),
            ("database_url", len(settings.database_url) > 0),
            ("max_daily_loss", settings.max_daily_loss > 0),
            ("max_daily_profit", settings.max_daily_profit > 0),
        ]
        
        for name, valid in checks:
            if valid:
                print(f"✓ {name} is valid")
            else:
                errors.append(f"{name} is invalid")
        
        # Warnings for missing API keys
        if not settings.kite_api_key:
            print("⚠ KITE_API_KEY not set (required for live data)")
        else:
            print("✓ KITE_API_KEY is set")
        
        if not settings.openai_api_key:
            print("⚠ OPENAI_API_KEY not set (required for AI signals)")
        else:
            print("✓ OPENAI_API_KEY is set")
        
    except Exception as e:
        errors.append(f"Configuration: {e}")
    
    return errors


def main():
    """Run all tests"""
    print("=" * 60)
    print("AI Auto Trading System - Installation Test")
    print("=" * 60)
    print()
    
    all_errors = []
    
    # Test imports
    errors = test_imports()
    all_errors.extend(errors)
    
    # Test app imports
    errors = test_app_imports()
    all_errors.extend(errors)
    
    # Test calculations
    errors = test_calculations()
    all_errors.extend(errors)
    
    # Test configuration
    errors = test_configuration()
    all_errors.extend(errors)
    
    # Summary
    print("\n" + "=" * 60)
    if all_errors:
        print("❌ TESTS FAILED")
        print("\nErrors found:")
        for error in all_errors:
            print(f"  - {error}")
        print("\nPlease fix these errors before running the system.")
        return 1
    else:
        print("✅ ALL TESTS PASSED")
        print("\nYour system is ready to use!")
        print("\nNext steps:")
        print("1. Configure .env with your API keys")
        print("2. Start PostgreSQL database")
        print("3. Run: python -m uvicorn app.main:app --reload")
        print("4. Visit: http://localhost:8000")
        return 0


if __name__ == "__main__":
    sys.exit(main())
