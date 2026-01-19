"""
Risk Manager - Enforces all risk constraints
Critical safety component that prevents excessive losses
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime, date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.config import settings
from app.models import DailyStats, Trade

logger = logging.getLogger(__name__)


class RiskManager:
    """Enforce risk constraints and safety rules"""
    
    def __init__(self):
        """Initialize risk manager"""
        self.is_trading_stopped = False
        self.stop_reason = ""
    
    async def get_daily_stats(self, db: AsyncSession, user_id: int) -> Optional[DailyStats]:
        """
        Get or create daily stats for today
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            DailyStats object
        """
        try:
            today = date.today()
            
            # Try to get existing stats
            result = await db.execute(
                select(DailyStats).where(
                    DailyStats.user_id == user_id,
                    DailyStats.date == today
                )
            )
            stats = result.scalar_one_or_none()
            
            # Create if doesn't exist
            if not stats:
                stats = DailyStats(
                    user_id=user_id,
                    date=today,
                    mode=settings.trading_mode
                )
                db.add(stats)
                await db.commit()
                await db.refresh(stats)
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get daily stats: {e}")
            return None
    
    async def check_daily_limits(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """
        Check if daily trading limits have been reached
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Dictionary with limit check results
        """
        try:
            stats = await self.get_daily_stats(db, user_id)
            
            if not stats:
                return {
                    "can_trade": False,
                    "reason": "Failed to get daily stats"
                }
            
            # Check if already stopped
            if stats.is_stopped != "active":
                return {
                    "can_trade": False,
                    "reason": f"Trading stopped: {stats.stopped_reason}",
                    "stopped_at": stats.stopped_at,
                    "stats": stats
                }
            
            # Check max profit
            if stats.net_pnl >= settings.max_daily_profit:
                await self._stop_trading(
                    db,
                    stats,
                    "stopped_profit",
                    f"Max daily profit reached: {stats.net_pnl}"
                )
                return {
                    "can_trade": False,
                    "reason": f"Max daily profit reached: {stats.net_pnl}",
                    "stats": stats
                }
            
            # Check max loss
            if stats.net_pnl <= -settings.max_daily_loss:
                await self._stop_trading(
                    db,
                    stats,
                    "stopped_loss",
                    f"Max daily loss reached: {stats.net_pnl}"
                )
                return {
                    "can_trade": False,
                    "reason": f"Max daily loss reached: {stats.net_pnl}",
                    "stats": stats
                }
            
            # Check max trades
            if stats.total_trades >= settings.max_trades_per_day:
                await self._stop_trading(
                    db,
                    stats,
                    "stopped_trades",
                    f"Max daily trades reached: {stats.total_trades}"
                )
                return {
                    "can_trade": False,
                    "reason": f"Max daily trades reached: {stats.total_trades}",
                    "stats": stats
                }
            
            # All checks passed
            return {
                "can_trade": True,
                "reason": "All limits OK",
                "stats": stats,
                "remaining_profit": settings.max_daily_profit - stats.net_pnl,
                "remaining_loss": settings.max_daily_loss + stats.net_pnl,
                "remaining_trades": settings.max_trades_per_day - stats.total_trades
            }
            
        except Exception as e:
            logger.error(f"Failed to check daily limits: {e}")
            return {
                "can_trade": False,
                "reason": f"Error checking limits: {str(e)}"
            }
    
    async def _stop_trading(
        self,
        db: AsyncSession,
        stats: DailyStats,
        status: str,
        reason: str
    ) -> None:
        """
        Stop trading for the day
        
        Args:
            db: Database session
            stats: DailyStats object
            status: Status code
            reason: Reason for stopping
        """
        try:
            stats.is_stopped = status
            stats.stopped_reason = reason
            stats.stopped_at = datetime.now(settings.tz).strftime("%H:%M:%S")
            
            await db.commit()
            
            self.is_trading_stopped = True
            self.stop_reason = reason
            
            logger.critical(f"TRADING STOPPED: {reason}")
            
        except Exception as e:
            logger.error(f"Failed to stop trading: {e}")
    
    async def validate_trade(
        self,
        db: AsyncSession,
        user_id: int,
        trade_value: float
    ) -> Dict[str, Any]:
        """
        Validate if a trade can be executed
        
        Args:
            db: Database session
            user_id: User ID
            trade_value: Estimated trade value
            
        Returns:
            Validation result
        """
        try:
            # Check daily limits
            limit_check = await self.check_daily_limits(db, user_id)
            
            if not limit_check["can_trade"]:
                return limit_check
            
            # Check trade value against max loss per trade
            if trade_value > settings.max_loss_per_trade:
                return {
                    "can_trade": False,
                    "reason": f"Trade value {trade_value} exceeds max loss per trade {settings.max_loss_per_trade}"
                }
            
            # Check budget
            if trade_value > settings.user_budget:
                return {
                    "can_trade": False,
                    "reason": f"Trade value {trade_value} exceeds budget {settings.user_budget}"
                }
            
            # All validations passed
            return {
                "can_trade": True,
                "reason": "Trade validated"
            }
            
        except Exception as e:
            logger.error(f"Failed to validate trade: {e}")
            return {
                "can_trade": False,
                "reason": f"Validation error: {str(e)}"
            }
    
    def calculate_stop_loss(self, entry_price: float, trade_type: str) -> float:
        """
        Calculate stop loss price
        
        Args:
            entry_price: Entry price
            trade_type: BUY or SELL
            
        Returns:
            Stop loss price
        """
        try:
            sl_percent = settings.stop_loss_percent / 100
            
            if trade_type == "BUY":
                # Stop loss below entry for long positions
                stop_loss = entry_price * (1 - sl_percent)
            else:
                # Stop loss above entry for short positions
                stop_loss = entry_price * (1 + sl_percent)
            
            return round(stop_loss, 2)
            
        except Exception as e:
            logger.error(f"Failed to calculate stop loss: {e}")
            return entry_price
    
    def calculate_target(self, entry_price: float, trade_type: str) -> float:
        """
        Calculate target price
        
        Args:
            entry_price: Entry price
            trade_type: BUY or SELL
            
        Returns:
            Target price
        """
        try:
            target_percent = settings.target_profit_percent / 100
            
            if trade_type == "BUY":
                # Target above entry for long positions
                target = entry_price * (1 + target_percent)
            else:
                # Target below entry for short positions
                target = entry_price * (1 - target_percent)
            
            return round(target, 2)
            
        except Exception as e:
            logger.error(f"Failed to calculate target: {e}")
            return entry_price
    
    def check_trailing_stop_loss(
        self,
        entry_price: float,
        current_price: float,
        highest_price: float,
        trade_type: str
    ) -> bool:
        """
        Check if trailing stop loss is hit
        
        Args:
            entry_price: Entry price
            current_price: Current market price
            highest_price: Highest price since entry
            trade_type: BUY or SELL
            
        Returns:
            True if trailing stop loss is hit
        """
        try:
            tsl_percent = settings.trailing_stop_loss_percent / 100
            
            if trade_type == "BUY":
                # For long positions
                trailing_sl = highest_price * (1 - tsl_percent)
                return current_price <= trailing_sl
            else:
                # For short positions
                lowest_price = highest_price  # In this context, it's actually lowest
                trailing_sl = lowest_price * (1 + tsl_percent)
                return current_price >= trailing_sl
                
        except Exception as e:
            logger.error(f"Failed to check trailing stop loss: {e}")
            return False
    
    async def update_daily_stats(
        self,
        db: AsyncSession,
        user_id: int,
        trade: Trade
    ) -> None:
        """
        Update daily statistics after trade execution
        
        Args:
            db: Database session
            user_id: User ID
            trade: Completed trade
        """
        try:
            stats = await self.get_daily_stats(db, user_id)
            
            if not stats:
                logger.error("Failed to get daily stats for update")
                return
            
            # Update trade counts
            stats.total_trades += 1
            
            if trade.net_pnl > 0:
                stats.winning_trades += 1
            elif trade.net_pnl < 0:
                stats.losing_trades += 1
            
            # Update P&L
            stats.gross_pnl += trade.gross_pnl or 0
            stats.total_brokerage += trade.brokerage or 0
            stats.net_pnl += trade.net_pnl or 0
            
            # Update max profit/drawdown
            if stats.net_pnl > stats.max_profit:
                stats.max_profit = stats.net_pnl
            
            if stats.net_pnl < stats.max_drawdown:
                stats.max_drawdown = stats.net_pnl
            
            await db.commit()
            
            logger.info(
                f"Daily stats updated: Trades={stats.total_trades}, "
                f"P&L={stats.net_pnl}"
            )
            
        except Exception as e:
            logger.error(f"Failed to update daily stats: {e}")


# Global risk manager instance
risk_manager = RiskManager()
