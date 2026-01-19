"""
Daily statistics model for tracking daily performance
"""

from sqlalchemy import Column, String, Float, Integer, Date, ForeignKey, Text
from .base import BaseModel


class DailyStats(BaseModel):
    """Daily trading statistics"""
    
    __tablename__ = "daily_stats"
    
    # User relationship
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Date
    date = Column(Date, nullable=False, unique=True, index=True)
    
    # Trading stats
    total_trades = Column(Integer, default=0, nullable=False)
    winning_trades = Column(Integer, default=0, nullable=False)
    losing_trades = Column(Integer, default=0, nullable=False)
    
    # P&L
    gross_pnl = Column(Float, default=0.0, nullable=False)
    total_brokerage = Column(Float, default=0.0, nullable=False)
    net_pnl = Column(Float, default=0.0, nullable=False)
    
    # Drawdown
    max_drawdown = Column(Float, default=0.0, nullable=False)
    max_profit = Column(Float, default=0.0, nullable=False)
    
    # Mode
    mode = Column(String(20), nullable=False)  # paper or live
    
    # Status
    is_stopped = Column(String(20), default="active")  # active, stopped_profit, stopped_loss, stopped_trades
    stopped_reason = Column(Text, nullable=True)
    stopped_at = Column(String(10), nullable=True)  # Time when stopped
    
    # Win rate
    @property
    def win_rate(self) -> float:
        """Calculate win rate percentage"""
        if self.total_trades == 0:
            return 0.0
        return (self.winning_trades / self.total_trades) * 100
    
    def __repr__(self):
        return (
            f"<DailyStats(date={self.date}, trades={self.total_trades}, "
            f"pnl={self.net_pnl}, mode={self.mode})>"
        )
