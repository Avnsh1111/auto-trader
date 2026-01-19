"""
Tests for Strategy Engine
"""

import pytest
import pandas as pd
from app.core.strategy import strategy_engine


class TestStrategyEngine:
    """Test strategy calculations"""
    
    def test_calculate_rsi(self):
        """Test RSI calculation"""
        # Create sample data
        df = pd.DataFrame({
            'close': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109, 111, 110, 112, 114, 113]
        })
        
        rsi = strategy_engine.calculate_rsi(df, period=14)
        
        # RSI should be between 0 and 100
        assert all(0 <= val <= 100 for val in rsi.dropna())
        assert len(rsi) == len(df)
    
    def test_calculate_ema(self):
        """Test EMA calculation"""
        df = pd.DataFrame({
            'close': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109]
        })
        
        ema = strategy_engine.calculate_ema(df, period=5)
        
        assert len(ema) == len(df)
        assert not ema.empty
    
    def test_calculate_vwap(self):
        """Test VWAP calculation"""
        df = pd.DataFrame({
            'high': [102, 104, 103, 105, 107],
            'low': [98, 100, 99, 101, 103],
            'close': [100, 102, 101, 103, 105],
            'volume': [1000, 1200, 1100, 1300, 1400]
        })
        
        vwap = strategy_engine.calculate_vwap(df)
        
        assert len(vwap) == len(df)
        assert all(vwap > 0)
    
    def test_analyze_trend(self):
        """Test trend analysis"""
        df = pd.DataFrame({
            'close': [100, 102, 104, 106, 108],
            'high': [102, 104, 106, 108, 110],
            'low': [98, 100, 102, 104, 106],
            'volume': [1000, 1100, 1200, 1300, 1400]
        })
        
        # Add required indicators
        df['rsi'] = 60
        df['ema_short'] = 105
        df['ema_long'] = 100
        df['vwap'] = 103
        df['in_uptrend'] = True
        
        trend = strategy_engine.analyze_trend(df)
        
        assert trend in ["BULLISH", "BEARISH", "NEUTRAL"]
    
    def test_calculate_support_resistance(self):
        """Test support/resistance calculation"""
        df = pd.DataFrame({
            'high': [105, 107, 106, 108, 110],
            'low': [95, 97, 96, 98, 100],
            'close': [100, 102, 101, 103, 105],
            'volume': [1000, 1100, 1200, 1300, 1400]
        })
        
        sr_levels = strategy_engine.calculate_support_resistance(df)
        
        assert 'support' in sr_levels
        assert 'resistance' in sr_levels
        assert sr_levels['support'] < sr_levels['resistance']


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
