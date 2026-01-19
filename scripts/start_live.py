#!/usr/bin/env python3
"""
Start the trading system in LIVE TRADING mode
⚠️ WARNING: This trades with REAL MONEY!
Use with extreme caution and only after thorough testing in paper mode.
"""

import os
import sys

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from app.config import settings
from app.services.trading_service import trading_service
from app.database import AsyncSessionLocal
import logging
import schedule
import time
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def run_trading_cycle():
    """Run one trading cycle"""
    async with AsyncSessionLocal() as db:
        try:
            logger.info("=== Running Trading Cycle (LIVE) ===")
            result = await trading_service.execute_trading_cycle(db, user_id=1)
            
            if result["success"]:
                logger.warning(f"⚠️ LIVE TRADE EXECUTED: {result['trade_id']}")
            else:
                logger.info(f"○ No trade: {result['reason']}")
            
            # Monitor open trades
            logger.info("Monitoring open trades...")
            monitor_result = await trading_service.monitor_open_trades(db, user_id=1)
            logger.info(f"Monitor result: {monitor_result['message']}")
            
        except Exception as e:
            logger.error(f"Error in trading cycle: {e}", exc_info=True)


def trading_job():
    """Job to be scheduled"""
    asyncio.run(run_trading_cycle())


def main():
    """Main function"""
    print("=" * 60)
    print("⚠️  WARNING: LIVE TRADING MODE ⚠️")
    print("=" * 60)
    print("")
    print("This script will trade with REAL MONEY on your Zerodha account!")
    print("")
    print("Before proceeding, ensure:")
    print("  1. You have tested thoroughly in paper mode")
    print("  2. You understand the risks involved")
    print("  3. You have verified all API credentials")
    print("  4. You have set appropriate risk limits")
    print("  5. You are monitoring the system actively")
    print("")
    print("=" * 60)
    print("")
    
    # Verify live trading mode
    if not settings.is_live_trading:
        logger.error("ERROR: Live trading is not enabled!")
        logger.error("To enable live trading:")
        logger.error("  1. Set TRADING_MODE=live in .env")
        logger.error("  2. Set LIVE_TRADING_ENABLED=true in .env")
        logger.error("  3. Ensure all API credentials are correct")
        sys.exit(1)
    
    # Additional confirmation
    print("Type 'I UNDERSTAND THE RISKS' to continue: ")
    confirmation = input().strip()
    
    if confirmation != "I UNDERSTAND THE RISKS":
        logger.error("Confirmation failed. Exiting.")
        sys.exit(1)
    
    print("")
    logger.warning("⚠️  LIVE TRADING MODE ACTIVATED ⚠️")
    logger.info(f"Trading Symbol: {settings.trading_symbol}")
    logger.info(f"Budget: ₹{settings.user_budget}")
    logger.info(f"Max Daily Loss: ₹{settings.max_daily_loss}")
    logger.info(f"Max Daily Profit: ₹{settings.max_daily_profit}")
    logger.info("")
    
    # Verify Kite connection
    if not trading_service.kite.is_connected:
        logger.error("ERROR: Kite Connect is not connected!")
        logger.error("Please check your API credentials and access token.")
        sys.exit(1)
    
    logger.info("✓ Kite Connect verified")
    
    # Schedule trading cycles
    schedule.every(1).minutes.do(trading_job)
    
    logger.warning("LIVE TRADING STARTED. Press Ctrl+C to stop.")
    logger.info("")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.warning("\nShutting down live trading system...")
        logger.warning("Please verify all open positions manually!")
        logger.info("Goodbye!")


if __name__ == "__main__":
    main()
