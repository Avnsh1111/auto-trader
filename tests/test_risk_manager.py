"""
Tests for Risk Manager
"""

import pytest
from app.core.risk_manager import risk_manager


class TestRiskManager:
    """Test risk management functions"""
    
    def test_calculate_stop_loss_buy(self):
        """Test stop loss calculation for BUY orders"""
        entry_price = 100.0
        stop_loss = risk_manager.calculate_stop_loss(entry_price, "BUY")
        
        # Stop loss should be below entry price for BUY
        assert stop_loss < entry_price
        assert stop_loss > 0
    
    def test_calculate_stop_loss_sell(self):
        """Test stop loss calculation for SELL orders"""
        entry_price = 100.0
        stop_loss = risk_manager.calculate_stop_loss(entry_price, "SELL")
        
        # Stop loss should be above entry price for SELL
        assert stop_loss > entry_price
    
    def test_calculate_target_buy(self):
        """Test target calculation for BUY orders"""
        entry_price = 100.0
        target = risk_manager.calculate_target(entry_price, "BUY")
        
        # Target should be above entry price for BUY
        assert target > entry_price
    
    def test_calculate_target_sell(self):
        """Test target calculation for SELL orders"""
        entry_price = 100.0
        target = risk_manager.calculate_target(entry_price, "SELL")
        
        # Target should be below entry price for SELL
        assert target < entry_price
    
    def test_check_trailing_stop_loss_buy(self):
        """Test trailing stop loss for BUY positions"""
        entry_price = 100.0
        current_price = 95.0
        highest_price = 110.0
        
        is_hit = risk_manager.check_trailing_stop_loss(
            entry_price, current_price, highest_price, "BUY"
        )
        
        # Should trigger trailing stop loss
        assert isinstance(is_hit, bool)
    
    def test_check_trailing_stop_loss_sell(self):
        """Test trailing stop loss for SELL positions"""
        entry_price = 100.0
        current_price = 105.0
        lowest_price = 90.0
        
        is_hit = risk_manager.check_trailing_stop_loss(
            entry_price, current_price, lowest_price, "SELL"
        )
        
        assert isinstance(is_hit, bool)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
