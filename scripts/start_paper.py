#!/usr/bin/env python3
"""
Start the trading system in PAPER TRADING mode
Safe mode for testing strategies without real money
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
            logger.info("=== Running Trading Cycle ===")
            result = await trading_service.execute_trading_cycle(db, user_id=1)
            
            if result["success"]:
                logger.info(f"✓ Trade executed: {result['trade_id']}")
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
    logger.info("=" * 60)
    logger.info("STARTING PAPER TRADING MODE")
    logger.info("=" * 60)
    
    # Verify paper trading mode
    if not settings.is_paper_trading:
        logger.error("ERROR: System is not in paper trading mode!")
        logger.error("Please set TRADING_MODE=paper and LIVE_TRADING_ENABLED=false in .env")
        sys.exit(1)
    
    logger.info("✓ Paper Trading Mode Confirmed")
    logger.info(f"✓ Trading Symbol: {settings.trading_symbol}")
    logger.info(f"✓ Budget: ₹{settings.user_budget}")
    logger.info(f"✓ Max Daily Loss: ₹{settings.max_daily_loss}")
    logger.info(f"✓ Max Daily Profit: ₹{settings.max_daily_profit}")
    logger.info("")
    
    # Schedule trading cycles
    # Run every minute during trading hours for demonstration
    # In production, adjust frequency as needed
    schedule.every(1).minutes.do(trading_job)
    
    logger.info("Scheduler started. Press Ctrl+C to stop.")
    logger.info("")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("\nShutting down paper trading system...")
        logger.info("Goodbye!")


if __name__ == "__main__":
    main()
