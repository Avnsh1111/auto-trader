"""
Tests for AI Engine
"""

import pytest
from app.core.ai_engine import ai_engine


class TestAIEngine:
    """Test AI engine functions"""
    
    def test_validate_signal_valid(self):
        """Test validation of valid signal"""
        signal = {
            "action": "BUY",
            "confidence": 0.85,
            "reason": "Strong bullish trend with high momentum",
            "risk_level": "LOW"
        }
        
        # Should not raise exception
        ai_engine._validate_signal(signal)
    
    def test_validate_signal_invalid_action(self):
        """Test validation rejects invalid action"""
        signal = {
            "action": "INVALID",
            "confidence": 0.85,
            "reason": "Test",
            "risk_level": "LOW"
        }
        
        with pytest.raises(ValueError):
            ai_engine._validate_signal(signal)
    
    def test_validate_signal_invalid_confidence(self):
        """Test validation rejects invalid confidence"""
        signal = {
            "action": "BUY",
            "confidence": 1.5,  # Out of range
            "reason": "Test",
            "risk_level": "LOW"
        }
        
        with pytest.raises(ValueError):
            ai_engine._validate_signal(signal)
    
    def test_validate_signal_invalid_risk(self):
        """Test validation rejects invalid risk level"""
        signal = {
            "action": "BUY",
            "confidence": 0.85,
            "reason": "Test",
            "risk_level": "INVALID"
        }
        
        with pytest.raises(ValueError):
            ai_engine._validate_signal(signal)
    
    def test_validate_signal_missing_field(self):
        """Test validation rejects missing fields"""
        signal = {
            "action": "BUY",
            "confidence": 0.85,
            # Missing reason and risk_level
        }
        
        with pytest.raises(ValueError):
            ai_engine._validate_signal(signal)
    
    def test_build_prompt(self):
        """Test prompt building"""
        market_data = {
            "current_time": "2024-01-16 10:00:00",
            "symbol": "BANKNIFTY",
            "ltp": 45000,
            "strike": 45100,
            "option_type": "CE",
            "rsi": 65,
            "ema_short": 45050,
            "ema_long": 44900,
            "supertrend": "BULLISH",
            "vwap": 44950,
            "volume": 100000,
            "call_oi": 50000,
            "put_oi": 45000,
            "pcr_ratio": 0.9,
            "volatility": 1.5,
            "trend": "BULLISH",
            "support": 44800,
            "resistance": 45200
        }
        
        prompt = ai_engine.build_prompt(market_data)
        
        assert isinstance(prompt, str)
        assert len(prompt) > 0
        assert "BANKNIFTY" in prompt
        assert "45000" in prompt


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
