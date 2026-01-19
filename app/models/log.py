"""
Log model for storing application logs
"""

from sqlalchemy import Column, String, Text, Index
from .base import BaseModel


class Log(BaseModel):
    """Application logs with context"""
    
    __tablename__ = "logs"
    
    level = Column(String(20), nullable=False, index=True)  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    message = Column(Text, nullable=False)
    context = Column(Text, nullable=True)  # JSON string with additional context
    module = Column(String(100), nullable=True)
    function = Column(String(100), nullable=True)
    line_number = Column(String(10), nullable=True)
    
    __table_args__ = (
        Index('idx_level_created', 'level', 'created_at'),
    )
    
    def __repr__(self):
        return f"<Log(level={self.level}, message={self.message[:50]})>"
