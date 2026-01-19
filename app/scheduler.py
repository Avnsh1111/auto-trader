"""
Automated Trading Scheduler
Runs trading cycle at configured intervals
"""

import logging
import asyncio
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from app.config import settings
from app.database import AsyncSessionLocal
from app.services.trading_service import trading_service
from app.websocket_manager import ws_manager

logger = logging.getLogger(__name__)


class TradingScheduler:
    """Automated trading scheduler"""
    
    def __init__(self):
        """Initialize scheduler"""
        self.scheduler = AsyncIOScheduler()
        self.is_running = False
        self.user_id = 1  # Default user ID
        
    async def execute_trading_cycle(self):
        """Execute trading cycle - checks for BUY or monitors for SELL"""
        try:
            # Check if within trading hours
            current_time = datetime.now(settings.tz).time()
            start_time = datetime.strptime(settings.trading_start_time, "%H:%M:%S").time()
            end_time = datetime.strptime(settings.trading_end_time, "%H:%M:%S").time()
            
            if not (start_time <= current_time <= end_time):
                logger.info(f"⏰ Outside trading hours ({current_time.strftime('%H:%M:%S')})")
                await ws_manager.broadcast_scheduler_event("outside_hours", {
                    "current_time": current_time.strftime('%H:%M:%S'),
                    "trading_hours": f"{settings.trading_start_time} - {settings.trading_end_time}"
                })
                return
            
            logger.info("")
            logger.info("=" * 80)
            logger.info(f"⏰ SCHEDULED TRADING CHECK - {datetime.now(settings.tz).strftime('%H:%M:%S')}")
            logger.info("=" * 80)
            
            # Broadcast check start
            await ws_manager.broadcast_scheduler_event("check_start", {
                "time": datetime.now(settings.tz).strftime('%H:%M:%S')
            })
            
            async with AsyncSessionLocal() as db:
                # Check for open positions
                from app.models import Trade
                from sqlalchemy import select, and_
                
                result = await db.execute(
                    select(Trade).where(
                        and_(
                            Trade.user_id == self.user_id,
                            Trade.status == "OPEN"
                        )
                    )
                )
                open_positions = result.scalars().all()
                
                if open_positions:
                    # Have open position - monitor for exit
                    logger.info(f"📊 Monitoring {len(open_positions)} open position(s) for exit signals...")
                    
                    positions_data = []
                    for position in open_positions:
                        logger.info(f"   - {position.symbol} {position.strike}{position.option_type} {position.trade_type}")
                        logger.info(f"     Entry: ₹{position.entry_price:.2f}, Current P&L: ₹{position.pnl or 0:.2f}")
                        positions_data.append({
                            "symbol": f"{position.symbol} {position.strike}{position.option_type}",
                            "type": position.trade_type,
                            "entry": position.entry_price,
                            "pnl": position.pnl or 0
                        })
                    
                    # Broadcast monitoring start
                    await ws_manager.broadcast_log("info", f"Monitoring {len(open_positions)} open position(s)", {
                        "positions": positions_data
                    })
                    
                    # Monitor trades
                    result = await trading_service.monitor_open_trades(db, self.user_id)
                    
                    if result.get("success"):
                        closed = result.get("closed_trades", [])
                        if closed:
                            logger.info(f"✅ Closed {len(closed)} position(s)")
                            await ws_manager.broadcast_trade_event("position_closed", {
                                "count": len(closed),
                                "trade_ids": closed
                            })
                        else:
                            logger.info("📈 All positions continue - no exit signals yet")
                            await ws_manager.broadcast_log("info", "All positions continue - no exit signals")
                    else:
                        logger.warning(f"⚠️  Monitoring result: {result.get('message')}")
                        await ws_manager.broadcast_log("warning", f"Monitoring result: {result.get('message')}")
                
                else:
                    # No open position - look for entry
                    logger.info("🔍 No open positions - looking for BUY opportunity...")
                    await ws_manager.broadcast_log("info", "No open positions - looking for BUY opportunity")
                    
                    result = await trading_service.execute_trading_cycle(db, self.user_id)
                    
                    if result.get("success"):
                        logger.info(f"✅ Trade executed! Trade ID: {result.get('trade_id')}")
                        await ws_manager.broadcast_trade_event("trade_executed", {
                            "trade_id": result.get('trade_id'),
                            "signal": result.get('signal'),
                            "details": result.get('trade_details')
                        })
                    else:
                        reason = result.get("reason", "Unknown")
                        stage = result.get("stage", "Unknown")
                        signal = result.get("signal", {})
                        logger.info(f"⏸️  No trade: {reason} (stage: {stage})")
                        await ws_manager.broadcast_log("info", f"No trade: {reason}", {
                            "stage": stage,
                            "signal": signal
                        })
                        
                        # Broadcast AI signal if available
                        if signal:
                            await ws_manager.broadcast_ai_signal(signal)
            
            logger.info("=" * 80)
            logger.info("")
            
            # Broadcast check complete
            await ws_manager.broadcast_scheduler_event("check_complete", {
                "time": datetime.now(settings.tz).strftime('%H:%M:%S')
            })
            
        except Exception as e:
            logger.error(f"❌ Scheduled trading cycle failed: {e}", exc_info=True)
    
    def start(self):
        """Start the scheduler"""
        try:
            if self.is_running:
                logger.warning("⚠️  Scheduler already running")
                return
            
            # Get interval from settings (default 5 minutes)
            interval_minutes = settings.auto_trading_interval_minutes
            
            logger.info("")
            logger.info("=" * 80)
            logger.info("🤖 STARTING AUTOMATED TRADING SCHEDULER")
            logger.info("=" * 80)
            logger.info(f"Interval: Every {interval_minutes} minute(s)")
            logger.info(f"Trading Hours: {settings.trading_start_time} - {settings.trading_end_time}")
            logger.info(f"User ID: {self.user_id}")
            logger.info(f"Mode: {settings.trading_mode.upper()}")
            logger.info("=" * 80)
            logger.info("")
            
            # Add job to scheduler
            self.scheduler.add_job(
                self.execute_trading_cycle,
                trigger=IntervalTrigger(minutes=interval_minutes),
                id="trading_cycle",
                name="Automated Trading Cycle",
                replace_existing=True,
                max_instances=1  # Only one instance at a time
            )
            
            # Start scheduler
            self.scheduler.start()
            self.is_running = True
            
            logger.info(f"✅ Scheduler started - next check in {interval_minutes} minute(s)")
            logger.info("")
            
        except Exception as e:
            logger.error(f"❌ Failed to start scheduler: {e}", exc_info=True)
    
    def stop(self):
        """Stop the scheduler"""
        try:
            if not self.is_running:
                logger.warning("⚠️  Scheduler not running")
                return
            
            logger.info("")
            logger.info("=" * 80)
            logger.info("🛑 STOPPING AUTOMATED TRADING SCHEDULER")
            logger.info("=" * 80)
            
            self.scheduler.shutdown(wait=False)
            self.is_running = False
            
            logger.info("✅ Scheduler stopped")
            logger.info("=" * 80)
            logger.info("")
            
        except Exception as e:
            logger.error(f"❌ Failed to stop scheduler: {e}", exc_info=True)
    
    def get_status(self):
        """Get scheduler status"""
        return {
            "running": self.is_running,
            "interval_minutes": settings.auto_trading_interval_minutes,
            "next_run": self.scheduler.get_jobs()[0].next_run_time.isoformat() if self.is_running and self.scheduler.get_jobs() else None,
            "user_id": self.user_id,
            "mode": settings.trading_mode
        }


# Global scheduler instance
scheduler = TradingScheduler()
