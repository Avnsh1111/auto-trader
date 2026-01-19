"""
Trading Service - Main orchestrator for trading operations
Combines all components to execute complete trading workflow
"""

import logging
import random
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from app.config import settings
from app.core.kite_client import kite_client
from app.core.ai_engine import ai_engine
from app.core.strategy import strategy_engine
from app.core.risk_manager import risk_manager
from app.core.order_manager import order_manager

logger = logging.getLogger(__name__)


class TradingService:
    """Main trading service orchestrator"""
    
    def __init__(self):
        """Initialize trading service"""
        self.kite = kite_client
        self.ai = ai_engine
        self.strategy = strategy_engine
        self.risk = risk_manager
        self.orders = order_manager
    
    async def execute_trading_cycle(
        self,
        db: AsyncSession,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Execute one complete trading cycle
        
        Steps:
        1. Check risk limits
        2. Check trading time
        3. Get instrument details
        4. Fetch market data
        5. Get AI signal
        6. Validate signal
        7. Execute trade if approved
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Dictionary with cycle results
        """
        try:
            logger.info("")
            logger.info("=" * 80)
            logger.info("🚀 STARTING TRADING CYCLE")
            logger.info("=" * 80)
            logger.info(f"Mode: {settings.trading_mode.upper()}")
            logger.info(f"User ID: {user_id}")
            logger.info(f"Timestamp: {datetime.now(settings.tz).strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info("=" * 80)
            logger.info("")
            
            # Check if Kite is connected (only required for live trading)
            if settings.is_live_trading and not self.kite.is_connected:
                logger.error("✗ Kite client not connected (required for live trading)")
                return {
                    "success": False,
                    "reason": "Kite client not connected. Please add API credentials to .env file.",
                    "stage": "kite_check"
                }
            
            # For paper trading without Kite, we'll use simulated data
            if not self.kite.is_connected:
                logger.warning("⚠ Kite not connected - using simulated data for paper trading")
            else:
                logger.info("✓ Kite API connected")
            
            # Fetch user from database
            from app.models import User
            from sqlalchemy import select
            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            
            if not user:
                logger.error(f"✗ User not found with ID: {user_id}")
                return {
                    "success": False,
                    "reason": f"User not found with ID: {user_id}",
                    "stage": "user_check"
                }
            
            logger.info(f"✓ User loaded: {user.name} (Budget: ₹{user.budget:.2f})")
            
            # Step 1: Check risk limits
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 1: Checking Risk Limits")
            logger.info("=" * 60)
            limit_check = await self.risk.check_daily_limits(db, user_id)
            
            if not limit_check["can_trade"]:
                logger.error(f"✗ Risk check FAILED: {limit_check['reason']}")
                return {
                    "success": False,
                    "reason": limit_check["reason"],
                    "stage": "risk_check"
                }
            
            logger.info("✓ Risk check PASSED")
            logger.info(f"  - Remaining trades: {limit_check.get('remaining_trades', 'N/A')}")
            logger.info(f"  - Remaining profit: ₹{limit_check.get('remaining_profit', 0):.2f}")
            logger.info(f"  - Remaining loss buffer: ₹{limit_check.get('remaining_loss', 0):.2f}")
            
            # Step 2: Check trading time
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 2: Checking Trading Time")
            logger.info("=" * 60)
            current_time = datetime.now(settings.tz).strftime("%H:%M:%S")
            logger.info(f"Current time: {current_time}")
            logger.info(f"Trading window: {settings.trading_start_time} - {settings.trading_end_time}")
            
            if not self.strategy.is_trading_time():
                logger.error("✗ Outside trading hours")
                return {
                    "success": False,
                    "reason": "Outside trading hours",
                    "stage": "time_check"
                }
            
            if self.strategy.is_no_trade_zone():
                logger.error("✗ In no-trade zone")
                logger.error(f"  No-trade zone: {settings.no_trade_start_time} - {settings.no_trade_end_time}")
                return {
                    "success": False,
                    "reason": "In no-trade zone",
                    "stage": "time_check"
                }
            
            logger.info("✓ Time check PASSED")
            
            # Step 3: Get instrument details
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 3: Selecting Instrument")
            logger.info("=" * 60)
            symbol = settings.trading_symbol
            logger.info(f"Symbol: {symbol}")
            logger.info(f"Strike selection: {settings.strike_selection}")
            logger.info(f"Option type: {settings.option_type}")
            
            # Get ATM strike (simulated if Kite not connected)
            if self.kite.is_connected:
                logger.info("Fetching real ATM strike from Kite...")
                atm_strike = self.kite.get_atm_strike(symbol)
                expiry = self.kite.get_nearest_expiry(symbol)
                logger.info(f"✓ Real ATM strike: {atm_strike}")
            else:
                # Use simulated values for paper trading without Kite
                atm_strike = 45000.0  # Simulated Bank Nifty ATM
                expiry = datetime.now() + timedelta(days=7)  # Next week
                logger.info(f"⚠ Using simulated ATM strike: {atm_strike}")
            
            # Adjust strike based on selection
            strike = self._adjust_strike(atm_strike, settings.strike_selection)
            logger.info(f"✓ Selected strike: {strike} ({settings.strike_selection})")
            logger.info(f"✓ Expiry: {expiry.strftime('%Y-%m-%d')}")
            
            # Get option instrument (simulated if Kite not connected)
            if self.kite.is_connected:
                logger.info("Fetching option instrument from Kite...")
                option_instrument = self.kite.get_option_instrument(
                    symbol, strike, settings.option_type, expiry
                )
                logger.info(f"✓ Instrument: {option_instrument['tradingsymbol']}")
                logger.info(f"  - Lot size: {option_instrument['lot_size']}")
            else:
                # Simulated instrument for paper trading
                option_instrument = {
                    "tradingsymbol": f"{symbol}{expiry.strftime('%y%b').upper()}{int(strike)}{settings.option_type}",
                    "instrument_token": 12345,  # Dummy token
                    "lot_size": 15,  # Bank Nifty lot size
                    "strike": strike,
                    "expiry": expiry,
                    "exchange": settings.trading_exchange
                }
                logger.info(f"⚠ Simulated instrument: {option_instrument['tradingsymbol']}")
                logger.info(f"  - Lot size: {option_instrument['lot_size']}")
            
            # Step 4: Get market data and prepare context
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 4: Fetching Market Data")
            logger.info("=" * 60)
            
            if self.kite.is_connected:
                logger.info("Fetching real market data from Kite...")
                market_context = self.strategy.prepare_market_context(
                    option_instrument["instrument_token"],
                    symbol,
                    strike,
                    settings.option_type
                )
            else:
                # Use simulated market context for paper trading
                logger.info("⚠ Generating simulated market data...")
                market_context = {
                    "current_time": datetime.now(settings.tz).strftime("%Y-%m-%d %H:%M:%S"),
                    "symbol": symbol,
                    "ltp": strike + random.uniform(-100, 100),  # Simulated price near strike
                    "strike": strike,
                    "option_type": settings.option_type,
                    "rsi": random.uniform(40, 60),  # Neutral RSI
                    "ema_short": strike - random.uniform(0, 50),
                    "ema_long": strike - random.uniform(50, 100),
                    "vwap": strike,
                    "supertrend": random.choice(["BULLISH", "BEARISH"]),
                    "volume": random.randint(50000, 150000),
                    "call_oi": random.randint(20000, 50000),
                    "put_oi": random.randint(20000, 50000),
                    "pcr_ratio": random.uniform(0.8, 1.2),
                    "volatility": random.uniform(1.0, 2.0),
                    "trend": random.choice(["BULLISH", "BEARISH", "NEUTRAL"]),
                    "support": strike - 200,
                    "resistance": strike + 200
                }
            
            if not market_context:
                logger.error("✗ Failed to get market data")
                return {
                    "success": False,
                    "reason": "Failed to get market data",
                    "stage": "market_data"
                }
            
            logger.info("✓ Market data fetched successfully")
            logger.info(f"  - LTP: ₹{market_context['ltp']:.2f}")
            logger.info(f"  - RSI: {market_context['rsi']:.2f}")
            logger.info(f"  - Trend: {market_context['trend']}")
            logger.info(f"  - Volatility: {market_context['volatility']:.2f}%")
            
            # Step 4.5: Check for existing open positions
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 4.5: Checking Existing Positions")
            logger.info("=" * 60)
            
            from app.models import Trade
            from sqlalchemy import select, and_
            result = await db.execute(
                select(Trade).where(
                    and_(
                        Trade.user_id == user_id,
                        Trade.status == "OPEN"
                    )
                )
            )
            open_positions = result.scalars().all()
            
            if open_positions:
                logger.info(f"✓ Found {len(open_positions)} open position(s)")
                for pos in open_positions:
                    logger.info(f"  - {pos.symbol} {pos.strike}{pos.option_type} {pos.trade_type}")
                    logger.info(f"    Entry: ₹{pos.entry_price:.2f}, Qty: {pos.quantity}")
                logger.info("")
                logger.info("⚠️  Cannot open new position - already have open positions")
                logger.info("    Use 'Monitor Trades' to check exit signals for existing positions")
                return {
                    "success": False,
                    "reason": "Already have open positions. Monitor them for exit signals.",
                    "stage": "position_check",
                    "open_positions": [
                        {
                            "id": pos.id,
                            "symbol": f"{pos.symbol} {pos.strike}{pos.option_type}",
                            "type": pos.trade_type,
                            "entry": pos.entry_price,
                            "quantity": pos.quantity
                        } for pos in open_positions
                    ]
                }
            else:
                logger.info("✓ No open positions - looking for entry opportunity (BUY)")
            
            # Step 5: Get AI signal
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 5: Getting AI Trading Signal (ENTRY)")
            logger.info("=" * 60)
            
            # Add context that we're looking for entry
            market_context['looking_for'] = 'ENTRY'
            market_context['has_position'] = False
            
            ai_signal = await self.ai.get_trading_signal(market_context)
            
            logger.info(f"✓ AI Signal Received:")
            logger.info(f"  - Action: {ai_signal['action']}")
            logger.info(f"  - Confidence: {ai_signal['confidence']:.2f}")
            logger.info(f"  - Risk Level: {ai_signal['risk_level']}")
            logger.info(f"  - Reason: {ai_signal['reason'][:100]}...")
            
            # Step 6: Validate signal
            logger.info("=" * 60)
            logger.info("STEP 6: Validating AI Signal")
            logger.info("=" * 60)
            logger.info(f"Checking confidence: {ai_signal['confidence']:.2f} >= {settings.ai_confidence_threshold}")
            logger.info(f"Checking risk level: {ai_signal['risk_level']} in {settings.acceptable_risk_levels_list}")
            logger.info(f"Checking action: {ai_signal['action']} != HOLD")
            
            if not self.ai.validate_signal_against_rules(ai_signal):
                logger.error("✗ AI signal FAILED validation!")
                logger.error(f"  - Confidence threshold: {settings.ai_confidence_threshold}")
                logger.error(f"  - Acceptable risks: {settings.acceptable_risk_levels_list}")
                logger.error(f"  - Signal confidence: {ai_signal['confidence']:.2f}")
                logger.error(f"  - Signal risk: {ai_signal['risk_level']}")
                return {
                    "success": False,
                    "reason": "AI signal failed validation",
                    "stage": "signal_validation",
                    "signal": ai_signal,
                    "validation_details": {
                        "confidence_threshold": settings.ai_confidence_threshold,
                        "signal_confidence": ai_signal['confidence'],
                        "acceptable_risks": settings.acceptable_risk_levels_list,
                        "signal_risk": ai_signal['risk_level'],
                        "confidence_passed": ai_signal['confidence'] >= settings.ai_confidence_threshold,
                        "risk_passed": ai_signal['risk_level'] in settings.acceptable_risk_levels_list
                    }
                }
            
            logger.info("✓ AI signal PASSED validation!")
            
            # Check if signal is HOLD
            if ai_signal["action"] == "HOLD":
                logger.warning("⚠ AI recommended HOLD - No trade executed")
                return {
                    "success": False,
                    "reason": "AI recommended HOLD - waiting for better opportunity",
                    "stage": "signal_validation",
                    "signal": ai_signal
                }
            
            # Check if signal is SELL when we need BUY (no open positions)
            if ai_signal["action"] == "SELL":
                logger.error("✗ AI suggested SELL but we have no open positions!")
                logger.error("   Cannot sell without buying first")
                logger.error("   Waiting for BUY signal...")
                return {
                    "success": False,
                    "reason": "AI suggested SELL but no open positions. Need BUY signal first.",
                    "stage": "signal_validation",
                    "signal": ai_signal
                }
            
            # Ensure we're only executing BUY for new entries
            if ai_signal["action"] != "BUY":
                logger.error(f"✗ Unexpected signal action: {ai_signal['action']}")
                return {
                    "success": False,
                    "reason": f"Unexpected signal action: {ai_signal['action']}",
                    "stage": "signal_validation",
                    "signal": ai_signal
                }
            
            logger.info("✓ BUY signal confirmed - proceeding with entry")
            
            # Step 7: Calculate position size
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 7: Calculating Position Size")
            logger.info("=" * 60)
            option_ltp = market_context["ltp"]
            lot_size = option_instrument["lot_size"]
            logger.info(f"Option LTP: ₹{option_ltp:.2f}")
            logger.info(f"Lot size: {lot_size}")
            logger.info(f"User budget: ₹{user.budget:.2f}")
            
            quantity = self._calculate_quantity(option_ltp, lot_size, user.budget)
            
            if quantity == 0:
                logger.error("✗ Insufficient budget for trade")
                logger.error(f"  Required: ₹{option_ltp * lot_size:.2f} per lot")
                logger.error(f"  Available: ₹{user.budget:.2f}")
                return {
                    "success": False,
                    "reason": "Insufficient budget for trade",
                    "stage": "position_sizing"
                }
            
            trade_value = option_ltp * quantity * lot_size
            
            logger.info(f"✓ Position size calculated")
            logger.info(f"  - Quantity: {quantity} lots")
            logger.info(f"  - Total shares: {quantity * lot_size}")
            logger.info(f"  - Trade value: ₹{trade_value:.2f}")
            
            # Step 8: Validate trade
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 8: Validating Trade")
            logger.info("=" * 60)
            logger.info(f"Trade value: ₹{trade_value:.2f}")
            trade_validation = await self.risk.validate_trade(db, user_id, trade_value)
            
            if not trade_validation["can_trade"]:
                logger.error(f"✗ Trade validation FAILED: {trade_validation['reason']}")
                return {
                    "success": False,
                    "reason": trade_validation["reason"],
                    "stage": "trade_validation"
                }
            
            logger.info("✓ Trade validation PASSED")
            
            # Step 9: Calculate stop loss and target
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 9: Calculating Stop Loss & Target")
            logger.info("=" * 60)
            stop_loss = self.risk.calculate_stop_loss(option_ltp, ai_signal["action"])
            target = self.risk.calculate_target(option_ltp, ai_signal["action"])
            
            logger.info(f"✓ Risk parameters calculated")
            logger.info(f"  - Entry: ₹{option_ltp:.2f}")
            logger.info(f"  - Stop Loss: ₹{stop_loss:.2f} (Risk: ₹{abs(option_ltp - stop_loss):.2f})")
            logger.info(f"  - Target: ₹{target:.2f} (Reward: ₹{abs(target - option_ltp):.2f})")
            logger.info(f"  - Risk:Reward = 1:{abs(target - option_ltp) / abs(option_ltp - stop_loss):.2f}")
            
            # Step 10: Execute trade
            logger.info("")
            logger.info("=" * 60)
            logger.info("STEP 10: Executing Trade")
            logger.info("=" * 60)
            logger.info(f"Placing {ai_signal['action']} order...")
            logger.info(f"  - Symbol: {symbol} {strike}{settings.option_type}")
            logger.info(f"  - Quantity: {quantity} lots ({quantity * lot_size} shares)")
            logger.info(f"  - Entry price: ₹{option_ltp:.2f}")
            logger.info(f"  - Stop loss: ₹{stop_loss:.2f}")
            logger.info(f"  - Target: ₹{target:.2f}")
            
            trade = await self.orders.execute_trade(
                db=db,
                user_id=user_id,
                symbol=symbol,
                strike=strike,
                expiry=expiry,
                option_type=settings.option_type,
                trade_type=ai_signal["action"],
                quantity=quantity,
                lot_size=lot_size,
                ai_signal=ai_signal,
                stop_loss=stop_loss,
                target=target
            )
            
            if not trade:
                logger.error("✗ Trade execution FAILED")
                return {
                    "success": False,
                    "reason": "Failed to execute trade",
                    "stage": "execution"
                }
            
            logger.info("")
            logger.info("=" * 80)
            logger.info("✅ TRADE EXECUTED SUCCESSFULLY!")
            logger.info("=" * 80)
            logger.info(f"Trade ID: {trade.id}")
            logger.info(f"Order ID: {trade.order_id}")
            logger.info(f"Status: {trade.status}")
            logger.info(f"Total Value: ₹{trade_value:.2f}")
            logger.info("=" * 80)
            logger.info("")
            
            return {
                "success": True,
                "reason": "Trade executed",
                "stage": "completed",
                "trade_id": trade.id,
                "signal": ai_signal,
                "trade_details": {
                    "symbol": trade.symbol,
                    "strike": trade.strike,
                    "option_type": trade.option_type,
                    "trade_type": trade.trade_type,
                    "quantity": trade.quantity,
                    "entry_price": trade.entry_price,
                    "stop_loss": trade.stop_loss,
                    "target": trade.target
                }
            }
            
        except Exception as e:
            logger.error("")
            logger.error("=" * 80)
            logger.error("❌ TRADING CYCLE FAILED - EXCEPTION OCCURRED")
            logger.error("=" * 80)
            logger.error(f"Error: {str(e)}")
            logger.error("=" * 80)
            logger.error("", exc_info=True)
            return {
                "success": False,
                "reason": f"Error: {str(e)}",
                "stage": "error",
                "error_details": str(e)
            }
    
    def _adjust_strike(self, atm_strike: float, strike_selection: str) -> float:
        """
        Adjust strike based on selection (ATM, ITM, OTM)
        
        Args:
            atm_strike: ATM strike price
            strike_selection: Strike selection type
            
        Returns:
            Adjusted strike price
        """
        strike_interval = 100  # For Bank Nifty
        
        adjustments = {
            "ATM": 0,
            "ITM1": -1,
            "ITM2": -2,
            "OTM1": 1,
            "OTM2": 2
        }
        
        adjustment = adjustments.get(strike_selection, 0)
        return atm_strike + (adjustment * strike_interval)
    
    def _calculate_quantity(self, option_price: float, lot_size: int, budget: float = None) -> int:
        """
        Calculate number of lots based on budget
        
        Args:
            option_price: Option premium
            lot_size: Lot size
            budget: User budget (optional, defaults to settings)
            
        Returns:
            Number of lots
        """
        if option_price <= 0:
            return 0
        
        if budget is None:
            budget = settings.user_budget
        
        max_quantity = int(budget / (option_price * lot_size))
        
        return max(0, max_quantity)
    
    async def monitor_open_trades(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """
        Monitor open trades for stop loss and target hits
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            Dictionary with monitoring results
        """
        try:
            from sqlalchemy import select
            from app.models import Trade
            
            # Get all open trades
            result = await db.execute(
                select(Trade).where(
                    Trade.user_id == user_id,
                    Trade.status == "open"
                )
            )
            open_trades = result.scalars().all()
            
            if not open_trades:
                return {
                    "success": True,
                    "message": "No open trades to monitor"
                }
            
            logger.info(f"Monitoring {len(open_trades)} open trades")
            
            closed_trades = []
            
            for trade in open_trades:
                # Get current price
                try:
                    option_instrument = self.kite.get_option_instrument(
                        trade.symbol, trade.strike, trade.option_type, trade.expiry
                    )
                    
                    if settings.is_paper_trading:
                        underlying_ltp = self.kite.get_ltp("NSE", trade.symbol)
                        current_price = self.orders._estimate_option_price(
                            underlying_ltp, trade.strike, trade.option_type, trade.expiry
                        )
                    else:
                        current_price = self.kite.get_ltp(
                            option_instrument["exchange"],
                            option_instrument["tradingsymbol"]
                        )
                    
                    # Check stop loss
                    if trade.trade_type == "BUY" and current_price <= trade.stop_loss:
                        logger.info(f"Stop loss hit for trade {trade.id}")
                        await self.orders.close_trade(db, trade, current_price)
                        closed_trades.append(trade.id)
                        
                        # Update daily stats
                        await self.risk.update_daily_stats(db, user_id, trade)
                    
                    elif trade.trade_type == "SELL" and current_price >= trade.stop_loss:
                        logger.info(f"Stop loss hit for trade {trade.id}")
                        await self.orders.close_trade(db, trade, current_price)
                        closed_trades.append(trade.id)
                        
                        # Update daily stats
                        await self.risk.update_daily_stats(db, user_id, trade)
                    
                    # Check target
                    elif trade.trade_type == "BUY" and current_price >= trade.target:
                        logger.info(f"Target hit for trade {trade.id}")
                        await self.orders.close_trade(db, trade, current_price)
                        closed_trades.append(trade.id)
                        
                        # Update daily stats
                        await self.risk.update_daily_stats(db, user_id, trade)
                    
                    elif trade.trade_type == "SELL" and current_price <= trade.target:
                        logger.info(f"Target hit for trade {trade.id}")
                        await self.orders.close_trade(db, trade, current_price)
                        closed_trades.append(trade.id)
                        
                        # Update daily stats
                        await self.risk.update_daily_stats(db, user_id, trade)
                    
                except Exception as e:
                    logger.error(f"Error monitoring trade {trade.id}: {e}")
                    continue
            
            return {
                "success": True,
                "message": f"Monitored {len(open_trades)} trades, closed {len(closed_trades)}",
                "closed_trades": closed_trades
            }
            
        except Exception as e:
            logger.error(f"Failed to monitor trades: {e}")
            return {
                "success": False,
                "reason": str(e)
            }


# Global trading service instance
trading_service = TradingService()
