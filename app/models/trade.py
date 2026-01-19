"""
Trade model for storing all trade executions
"""

from sqlalchemy import Column, String, Float, Integer, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship
from .base import BaseModel


class Trade(BaseModel):
    """Trade execution records"""
    
    __tablename__ = "trades"
    
    # User relationship
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Trade details
    symbol = Column(String(50), nullable=False, index=True)  # e.g., BANKNIFTY
    strike = Column(Float, nullable=False)  # Strike price
    expiry = Column(DateTime, nullable=False)  # Expiry date
    option_type = Column(String(5), nullable=False)  # CE or PE
    
    # Order details
    order_id = Column(String(100), nullable=True)  # Kite order ID (null for paper trading)
    trade_type = Column(String(10), nullable=False)  # BUY or SELL
    quantity = Column(Integer, nullable=False)
    lot_size = Column(Integer, nullable=False)
    
    # Pricing
    entry_price = Column(Float, nullable=False)
    exit_price = Column(Float, nullable=True)
    entry_time = Column(DateTime, nullable=False)
    exit_time = Column(DateTime, nullable=True)
    
    # P&L
    gross_pnl = Column(Float, nullable=True)
    brokerage = Column(Float, default=0.0)
    net_pnl = Column(Float, nullable=True)
    
    # Mode and status
    mode = Column(String(20), nullable=False, index=True)  # paper or live
    status = Column(String(20), nullable=False, default="open")  # open, closed, cancelled
    
    # AI decision context
    ai_confidence = Column(Float, nullable=True)
    ai_reason = Column(Text, nullable=True)
    ai_risk_level = Column(String(20), nullable=True)
    
    # Risk management
    stop_loss = Column(Float, nullable=True)
    target = Column(Float, nullable=True)
    
    # Metadata
    notes = Column(Text, nullable=True)
    
    def __repr__(self):
        return (
            f"<Trade(id={self.id}, symbol={self.symbol}, strike={self.strike}, "
            f"type={self.option_type}, pnl={self.net_pnl}, mode={self.mode})>"
        )
