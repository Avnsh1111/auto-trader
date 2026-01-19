"""
Order Manager - Handles order execution for both Paper and Live trading
Implements retry logic, order tracking, and trade recording
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.core.kite_client import kite_client
from app.models import Trade, User

logger = logging.getLogger(__name__)


class OrderManager:
    """Unified order management for paper and live trading"""
    
    def __init__(self):
        """Initialize order manager"""
        self.kite = kite_client
        self.active_orders: Dict[str, Dict] = {}
    
    async def execute_trade(
        self,
        db: AsyncSession,
        user_id: int,
        symbol: str,
        strike: float,
        expiry: datetime,
        option_type: str,
        trade_type: str,
        quantity: int,
        lot_size: int,
        ai_signal: Dict[str, Any],
        stop_loss: float,
        target: float
    ) -> Optional[Trade]:
        """
        Execute a trade (paper or live based on settings)
        
        Args:
            db: Database session
            user_id: User ID
            symbol: Symbol name
            strike: Strike price
            expiry: Expiry date
            option_type: CE or PE
            trade_type: BUY or SELL
            quantity: Quantity
            lot_size: Lot size
            ai_signal: AI decision context
            stop_loss: Stop loss price
            target: Target price
            
        Returns:
            Trade object if successful, None otherwise
        """
        try:
            if settings.is_paper_trading:
                logger.info("Executing PAPER trade")
                return await self._execute_paper_trade(
                    db, user_id, symbol, strike, expiry, option_type,
                    trade_type, quantity, lot_size, ai_signal, stop_loss, target
                )
            else:
                logger.warning("Executing LIVE trade")
                return await self._execute_live_trade(
                    db, user_id, symbol, strike, expiry, option_type,
                    trade_type, quantity, lot_size, ai_signal, stop_loss, target
                )
                
        except Exception as e:
            logger.error(f"Failed to execute trade: {e}")
            return None
    
    async def _execute_paper_trade(
        self,
        db: AsyncSession,
        user_id: int,
        symbol: str,
        strike: float,
        expiry: datetime,
        option_type: str,
        trade_type: str,
        quantity: int,
        lot_size: int,
        ai_signal: Dict[str, Any],
        stop_loss: float,
        target: float
    ) -> Optional[Trade]:
        """Execute paper trade (simulated)"""
        try:
            # Get current LTP for the option
            # In production, you would get the actual option instrument and its LTP
            # For paper trading, we simulate the price
            
            # Get underlying LTP (simulated if Kite not connected)
            if self.kite.is_connected:
                try:
                    # Bank Nifty is "NIFTY BANK" on NSE
                    nse_symbol = "NIFTY BANK" if symbol == "BANKNIFTY" else symbol
                    underlying_ltp = self.kite.get_ltp("NSE", nse_symbol)
                except Exception as e:
                    logger.warning(f"Failed to get LTP from Kite: {e}, using simulated price")
                    underlying_ltp = strike  # Use strike as simulated price
            else:
                underlying_ltp = strike  # Use strike as simulated price
                logger.info(f"Using simulated underlying LTP: {underlying_ltp}")
            
            # Simulate option price (simplified calculation)
            # In production, use proper option pricing or fetch actual LTP
            option_ltp = self._estimate_option_price(
                underlying_ltp, strike, option_type, expiry
            )
            
            # Apply slippage
            slippage_factor = settings.paper_trading_slippage / 100
            if trade_type == "BUY":
                entry_price = option_ltp * (1 + slippage_factor)
            else:
                entry_price = option_ltp * (1 - slippage_factor)
            
            # Create trade record
            trade = Trade(
                user_id=user_id,
                symbol=symbol,
                strike=strike,
                expiry=expiry,
                option_type=option_type,
                order_id=None,  # No order ID for paper trading
                trade_type=trade_type,
                quantity=quantity,
                lot_size=lot_size,
                entry_price=round(entry_price, 2),
                entry_time=datetime.utcnow(),
                mode="paper",
                status="open",
                ai_confidence=ai_signal.get("confidence"),
                ai_reason=ai_signal.get("reason"),
                ai_risk_level=ai_signal.get("risk_level"),
                stop_loss=stop_loss,
                target=target,
                brokerage=settings.paper_trading_brokerage
            )
            
            db.add(trade)
            await db.commit()
            await db.refresh(trade)
            
            logger.info(
                f"Paper trade executed: {trade_type} {quantity} {symbol} "
                f"{strike}{option_type} @ {entry_price}"
            )
            
            return trade
            
        except Exception as e:
            logger.error(f"Failed to execute paper trade: {e}")
            await db.rollback()
            return None
    
    async def _execute_live_trade(
        self,
        db: AsyncSession,
        user_id: int,
        symbol: str,
        strike: float,
        expiry: datetime,
        option_type: str,
        trade_type: str,
        quantity: int,
        lot_size: int,
        ai_signal: Dict[str, Any],
        stop_loss: float,
        target: float
    ) -> Optional[Trade]:
        """Execute live trade via Kite API"""
        try:
            # Get option instrument
            option_instrument = self.kite.get_option_instrument(
                symbol, strike, option_type, expiry
            )
            
            tradingsymbol = option_instrument["tradingsymbol"]
            exchange = option_instrument["exchange"]
            
            # Place order with retry logic
            order_id = await self._place_order_with_retry(
                tradingsymbol=tradingsymbol,
                exchange=exchange,
                transaction_type=trade_type,
                quantity=quantity * lot_size,
                order_type=settings.default_order_type
            )
            
            if not order_id:
                logger.error("Failed to place live order")
                return None
            
            # Wait for order to complete and get fill price
            entry_price = await self._get_order_fill_price(order_id)
            
            if not entry_price:
                logger.error("Failed to get order fill price")
                return None
            
            # Create trade record
            trade = Trade(
                user_id=user_id,
                symbol=symbol,
                strike=strike,
                expiry=expiry,
                option_type=option_type,
                order_id=order_id,
                trade_type=trade_type,
                quantity=quantity,
                lot_size=lot_size,
                entry_price=entry_price,
                entry_time=datetime.utcnow(),
                mode="live",
                status="open",
                ai_confidence=ai_signal.get("confidence"),
                ai_reason=ai_signal.get("reason"),
                ai_risk_level=ai_signal.get("risk_level"),
                stop_loss=stop_loss,
                target=target,
                brokerage=0.0  # Will be updated from actual brokerage
            )
            
            db.add(trade)
            await db.commit()
            await db.refresh(trade)
            
            logger.info(
                f"Live trade executed: {trade_type} {quantity} {tradingsymbol} "
                f"@ {entry_price} (Order ID: {order_id})"
            )
            
            return trade
            
        except Exception as e:
            logger.error(f"Failed to execute live trade: {e}")
            await db.rollback()
            return None
    
    async def _place_order_with_retry(
        self,
        tradingsymbol: str,
        exchange: str,
        transaction_type: str,
        quantity: int,
        order_type: str,
        price: Optional[float] = None
    ) -> Optional[str]:
        """
        Place order with retry logic
        
        Returns:
            Order ID if successful, None otherwise
        """
        for attempt in range(settings.order_retry_count):
            try:
                logger.info(f"Placing order (attempt {attempt + 1}/{settings.order_retry_count})")
                
                order_id = self.kite.place_order(
                    tradingsymbol=tradingsymbol,
                    exchange=exchange,
                    transaction_type=transaction_type,
                    quantity=quantity,
                    order_type=order_type,
                    price=price
                )
                
                return order_id
                
            except Exception as e:
                logger.error(f"Order placement attempt {attempt + 1} failed: {e}")
                
                if attempt < settings.order_retry_count - 1:
                    await asyncio.sleep(settings.order_retry_delay)
                else:
                    logger.error("All order placement attempts failed")
                    return None
        
        return None
    
    async def _get_order_fill_price(self, order_id: str) -> Optional[float]:
        """
        Get the fill price for an order
        
        Args:
            order_id: Order ID
            
        Returns:
            Average fill price if order is complete, None otherwise
        """
        try:
            # Poll order status with timeout
            max_wait_time = settings.order_timeout
            wait_interval = 1
            elapsed_time = 0
            
            while elapsed_time < max_wait_time:
                order_history = self.kite.get_order_history(order_id)
                
                if not order_history:
                    await asyncio.sleep(wait_interval)
                    elapsed_time += wait_interval
                    continue
                
                latest_status = order_history[-1]
                
                if latest_status["status"] == "COMPLETE":
                    return latest_status.get("average_price")
                elif latest_status["status"] in ["REJECTED", "CANCELLED"]:
                    logger.error(f"Order {order_id} was {latest_status['status']}")
                    return None
                
                await asyncio.sleep(wait_interval)
                elapsed_time += wait_interval
            
            logger.error(f"Timeout waiting for order {order_id} to complete")
            return None
            
        except Exception as e:
            logger.error(f"Failed to get order fill price: {e}")
            return None
    
    async def close_trade(
        self,
        db: AsyncSession,
        trade: Trade,
        exit_price: Optional[float] = None
    ) -> bool:
        """
        Close an open trade
        
        Args:
            db: Database session
            trade: Trade to close
            exit_price: Exit price (if None, will fetch current LTP)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if trade.status != "open":
                logger.warning(f"Trade {trade.id} is not open")
                return False
            
            # Determine exit price
            if exit_price is None:
                if settings.is_paper_trading:
                    # For paper trading, simulate exit price
                    if self.kite.is_connected:
                        try:
                            # Bank Nifty is "NIFTY BANK" on NSE
                            nse_symbol = "NIFTY BANK" if trade.symbol == "BANKNIFTY" else trade.symbol
                            underlying_ltp = self.kite.get_ltp("NSE", nse_symbol)
                        except Exception as e:
                            logger.warning(f"Failed to get LTP: {e}, using simulated price")
                            underlying_ltp = trade.strike
                    else:
                        underlying_ltp = trade.strike  # Use simulated price
                    
                    exit_price = self._estimate_option_price(
                        underlying_ltp, trade.strike, trade.option_type, trade.expiry
                    )
                else:
                    # For live trading, place closing order
                    option_instrument = self.kite.get_option_instrument(
                        trade.symbol, trade.strike, trade.option_type, trade.expiry
                    )
                    
                    tradingsymbol = option_instrument["tradingsymbol"]
                    exchange = option_instrument["exchange"]
                    
                    # Reverse transaction type
                    transaction_type = "SELL" if trade.trade_type == "BUY" else "BUY"
                    
                    # Place closing order
                    order_id = await self._place_order_with_retry(
                        tradingsymbol=tradingsymbol,
                        exchange=exchange,
                        transaction_type=transaction_type,
                        quantity=trade.quantity * trade.lot_size,
                        order_type="MARKET"
                    )
                    
                    if not order_id:
                        logger.error("Failed to place closing order")
                        return False
                    
                    exit_price = await self._get_order_fill_price(order_id)
                    
                    if not exit_price:
                        logger.error("Failed to get closing order fill price")
                        return False
            
            # Calculate P&L
            if trade.trade_type == "BUY":
                gross_pnl = (exit_price - trade.entry_price) * trade.quantity * trade.lot_size
            else:
                gross_pnl = (trade.entry_price - exit_price) * trade.quantity * trade.lot_size
            
            net_pnl = gross_pnl - trade.brokerage
            
            # Update trade
            trade.exit_price = round(exit_price, 2)
            trade.exit_time = datetime.utcnow()
            trade.gross_pnl = round(gross_pnl, 2)
            trade.net_pnl = round(net_pnl, 2)
            trade.status = "closed"
            
            await db.commit()
            
            logger.info(
                f"Trade {trade.id} closed: Entry={trade.entry_price}, "
                f"Exit={exit_price}, P&L={net_pnl}"
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to close trade: {e}")
            await db.rollback()
            return False
    
    def _estimate_option_price(
        self,
        spot_price: float,
        strike: float,
        option_type: str,
        expiry: datetime
    ) -> float:
        """
        Estimate option price (simplified for paper trading)
        In production, use proper option pricing model or fetch actual LTP
        
        Args:
            spot_price: Current spot price
            strike: Strike price
            option_type: CE or PE
            expiry: Expiry date
            
        Returns:
            Estimated option price
        """
        try:
            # Very simplified intrinsic value calculation
            if option_type == "CE":
                intrinsic = max(0, spot_price - strike)
            else:
                intrinsic = max(0, strike - spot_price)
            
            # Add some time value (simplified)
            days_to_expiry = (expiry - datetime.now()).days
            time_value = max(10, days_to_expiry * 2)
            
            option_price = intrinsic + time_value
            
            return max(1.0, option_price)  # Minimum price of 1
            
        except Exception as e:
            logger.error(f"Failed to estimate option price: {e}")
            return 10.0  # Default fallback price


# Global order manager instance
order_manager = OrderManager()
