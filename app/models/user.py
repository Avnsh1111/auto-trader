"""
User model for storing user information and API credentials
"""

from sqlalchemy import Column, String, Float, Boolean
from .base import BaseModel


class User(BaseModel):
    """User model with encrypted API credentials"""
    
    __tablename__ = "users"
    
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    api_key_encrypted = Column(String(500), nullable=True)  # Encrypted Kite API key
    api_secret_encrypted = Column(String(500), nullable=True)  # Encrypted Kite API secret
    access_token_encrypted = Column(String(500), nullable=True)  # Encrypted access token
    budget = Column(Float, default=50000.0, nullable=False)
    mode = Column(String(20), default="paper", nullable=False)  # paper or live
    is_active = Column(Boolean, default=True, nullable=False)
    is_admin = Column(Boolean, default=False, nullable=False)
    
    def __repr__(self):
        return f"<User(id={self.id}, name={self.name}, mode={self.mode})>"
