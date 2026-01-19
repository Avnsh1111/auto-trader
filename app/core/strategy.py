"""
Strategy Engine - Combines technical analysis with AI signals
Calculates indicators and prepares data for AI decision making
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime, time, timedelta
import pandas as pd
import numpy as np
from app.config import settings
from app.core.kite_client import kite_client

logger = logging.getLogger(__name__)


class StrategyEngine:
    """Technical analysis and strategy execution"""
    
    def __init__(self):
        """Initialize strategy engine"""
        self.kite = kite_client
    
    def calculate_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Calculate RSI (Relative Strength Index)
        
        Args:
            df: DataFrame with 'close' column
            period: RSI period
            
        Returns:
            RSI series
        """
        try:
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))
            
            return rsi
        except Exception as e:
            logger.error(f"Failed to calculate RSI: {e}")
            return pd.Series([50] * len(df))  # Neutral RSI as fallback
    
    def calculate_ema(self, df: pd.DataFrame, period: int) -> pd.Series:
        """
        Calculate EMA (Exponential Moving Average)
        
        Args:
            df: DataFrame with 'close' column
            period: EMA period
            
        Returns:
            EMA series
        """
        try:
            return df['close'].ewm(span=period, adjust=False).mean()
        except Exception as e:
            logger.error(f"Failed to calculate EMA: {e}")
            return df['close']
    
    def calculate_vwap(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate VWAP (Volume Weighted Average Price)
        
        Args:
            df: DataFrame with 'high', 'low', 'close', 'volume' columns
            
        Returns:
            VWAP series
        """
        try:
            typical_price = (df['high'] + df['low'] + df['close']) / 3
            vwap = (typical_price * df['volume']).cumsum() / df['volume'].cumsum()
            return vwap
        except Exception as e:
            logger.error(f"Failed to calculate VWAP: {e}")
            return df['close']
    
    def calculate_supertrend(
        self,
        df: pd.DataFrame,
        period: int = 10,
        multiplier: int = 3
    ) -> pd.DataFrame:
        """
        Calculate SuperTrend indicator
        
        Args:
            df: DataFrame with OHLC data
            period: ATR period
            multiplier: ATR multiplier
            
        Returns:
            DataFrame with supertrend columns
        """
        try:
            # Calculate ATR
            df['h-l'] = df['high'] - df['low']
            df['h-pc'] = abs(df['high'] - df['close'].shift(1))
            df['l-pc'] = abs(df['low'] - df['close'].shift(1))
            df['tr'] = df[['h-l', 'h-pc', 'l-pc']].max(axis=1)
            df['atr'] = df['tr'].rolling(window=period).mean()
            
            # Calculate basic bands
            df['upperband'] = ((df['high'] + df['low']) / 2) + (multiplier * df['atr'])
            df['lowerband'] = ((df['high'] + df['low']) / 2) - (multiplier * df['atr'])
            
            # Calculate SuperTrend
            df['in_uptrend'] = True
            
            for i in range(1, len(df)):
                if df['close'].iloc[i] > df['upperband'].iloc[i-1]:
                    df.loc[df.index[i], 'in_uptrend'] = True
                elif df['close'].iloc[i] < df['lowerband'].iloc[i-1]:
                    df.loc[df.index[i], 'in_uptrend'] = False
                else:
                    df.loc[df.index[i], 'in_uptrend'] = df['in_uptrend'].iloc[i-1]
            
            return df
        except Exception as e:
            logger.error(f"Failed to calculate SuperTrend: {e}")
            df['in_uptrend'] = True
            return df
    
    def get_market_data(
        self,
        instrument_token: int,
        interval: str = "5minute"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch and prepare market data with all indicators
        
        Args:
            instrument_token: Instrument token
            interval: Candle interval
            
        Returns:
            DataFrame with OHLC and indicators
        """
        try:
            # Fetch historical data
            to_date = datetime.now()
            from_date = to_date - timedelta(days=5)  # Last 5 days for sufficient data
            
            df = self.kite.get_historical_data(
                instrument_token=instrument_token,
                from_date=from_date,
                to_date=to_date,
                interval=interval
            )
            
            if df.empty:
                logger.error("No historical data received")
                return None
            
            # Calculate all indicators
            df['rsi'] = self.calculate_rsi(df, settings.rsi_period)
            df['ema_short'] = self.calculate_ema(df, settings.ema_short)
            df['ema_long'] = self.calculate_ema(df, settings.ema_long)
            df['vwap'] = self.calculate_vwap(df)
            df = self.calculate_supertrend(
                df,
                settings.supertrend_period,
                settings.supertrend_multiplier
            )
            
            return df
            
        except Exception as e:
            logger.error(f"Failed to get market data: {e}")
            return None
    
    def analyze_trend(self, df: pd.DataFrame) -> str:
        """
        Analyze market trend
        
        Args:
            df: DataFrame with indicators
            
        Returns:
            Trend string: BULLISH, BEARISH, or NEUTRAL
        """
        try:
            latest = df.iloc[-1]
            
            # Check EMA crossover
            ema_bullish = latest['ema_short'] > latest['ema_long']
            
            # Check SuperTrend
            supertrend_bullish = latest['in_uptrend']
            
            # Check price vs VWAP
            price_above_vwap = latest['close'] > latest['vwap']
            
            # Aggregate signals
            bullish_signals = sum([ema_bullish, supertrend_bullish, price_above_vwap])
            
            if bullish_signals >= 2:
                return "BULLISH"
            elif bullish_signals <= 1:
                return "BEARISH"
            else:
                return "NEUTRAL"
                
        except Exception as e:
            logger.error(f"Failed to analyze trend: {e}")
            return "NEUTRAL"
    
    def calculate_support_resistance(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate support and resistance levels
        
        Args:
            df: DataFrame with OHLC data
            
        Returns:
            Dictionary with support and resistance
        """
        try:
            # Use recent highs and lows
            recent_data = df.tail(20)
            
            resistance = recent_data['high'].max()
            support = recent_data['low'].min()
            
            return {
                "support": support,
                "resistance": resistance
            }
        except Exception as e:
            logger.error(f"Failed to calculate support/resistance: {e}")
            return {"support": 0.0, "resistance": 0.0}
    
    def calculate_volatility(self, df: pd.DataFrame) -> float:
        """
        Calculate volatility (standard deviation of returns)
        
        Args:
            df: DataFrame with 'close' column
            
        Returns:
            Volatility percentage
        """
        try:
            returns = df['close'].pct_change()
            volatility = returns.std() * 100
            return round(volatility, 2)
        except Exception as e:
            logger.error(f"Failed to calculate volatility: {e}")
            return 0.0
    
    def is_trading_time(self) -> bool:
        """
        Check if current time is within trading hours
        
        Returns:
            True if within trading hours, False otherwise
        """
        try:
            now = datetime.now(settings.tz).time()
            
            # Parse time strings
            start_time = time(*map(int, settings.trading_start_time.split(":")))
            end_time = time(*map(int, settings.trading_end_time.split(":")))
            
            return start_time <= now <= end_time
        except Exception as e:
            logger.error(f"Failed to check trading time: {e}")
            return False
    
    def is_no_trade_zone(self) -> bool:
        """
        Check if current time is in no-trade zone
        
        Returns:
            True if in no-trade zone, False otherwise
        """
        try:
            now = datetime.now(settings.tz).time()
            
            # Morning no-trade zone
            no_trade_start = time(*map(int, settings.no_trade_start_time.split(":")))
            no_trade_end = time(*map(int, settings.no_trade_end_time.split(":")))
            
            if no_trade_start <= now <= no_trade_end:
                return True
            
            # End of day no-trade zone
            eod_time = time(*map(int, settings.no_trade_eod_time.split(":")))
            
            if now >= eod_time:
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Failed to check no-trade zone: {e}")
            return True  # Safer to assume no-trade on error
    
    def prepare_market_context(
        self,
        instrument_token: int,
        symbol: str,
        strike: float,
        option_type: str
    ) -> Optional[Dict[str, Any]]:
        """
        Prepare complete market context for AI analysis
        
        Args:
            instrument_token: Instrument token
            symbol: Symbol name
            strike: Strike price
            option_type: CE or PE
            
        Returns:
            Dictionary with complete market context
        """
        try:
            # Get market data with indicators
            df = self.get_market_data(instrument_token)
            
            if df is None or df.empty:
                logger.error("No market data available")
                return None
            
            # Get latest values
            latest = df.iloc[-1]
            
            # Analyze trend
            trend = self.analyze_trend(df)
            
            # Support/Resistance
            sr_levels = self.calculate_support_resistance(df)
            
            # Volatility
            volatility = self.calculate_volatility(df)
            
            # Get option chain data (simplified - in production, fetch actual OI data)
            # For now, using placeholder values
            call_oi = 0
            put_oi = 0
            pcr_ratio = 1.0
            
            # Build context
            context = {
                "current_time": datetime.now(settings.tz).strftime("%Y-%m-%d %H:%M:%S"),
                "symbol": symbol,
                "ltp": float(latest['close']),
                "strike": strike,
                "option_type": option_type,
                "rsi": float(latest['rsi']),
                "ema_short": float(latest['ema_short']),
                "ema_long": float(latest['ema_long']),
                "vwap": float(latest['vwap']),
                "supertrend": "BULLISH" if latest['in_uptrend'] else "BEARISH",
                "volume": int(latest['volume']),
                "call_oi": call_oi,
                "put_oi": put_oi,
                "pcr_ratio": pcr_ratio,
                "volatility": volatility,
                "trend": trend,
                "support": float(sr_levels['support']),
                "resistance": float(sr_levels['resistance'])
            }
            
            return context
            
        except Exception as e:
            logger.error(f"Failed to prepare market context: {e}")
            return None


# Global strategy engine instance
strategy_engine = StrategyEngine()
