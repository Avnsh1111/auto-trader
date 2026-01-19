"""
Configuration management using Pydantic Settings
All configuration loaded from environment variables
"""

from typing import List, Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, validator
import pytz


class Settings(BaseSettings):
    """Application settings with validation"""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # ============================================
    # TRADING MODE
    # ============================================
    trading_mode: Literal["paper", "live"] = Field(default="paper")
    live_trading_enabled: bool = Field(default=False)
    
    # ============================================
    # ZERODHA KITE
    # ============================================
    kite_api_key: str = Field(default="")
    kite_api_secret: str = Field(default="")
    kite_access_token: str = Field(default="")
    kite_user_id: str = Field(default="")
    
    # ============================================
    # OPENAI
    # ============================================
    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-4o-mini")
    openai_max_tokens: int = Field(default=1000)
    openai_temperature: float = Field(default=0.2)
    
    # ============================================
    # DATABASE
    # ============================================
    database_url: str = Field(
        default="postgresql+asyncpg://trader:password@localhost:5432/auto_trader"
    )
    database_pool_size: int = Field(default=10)
    database_max_overflow: int = Field(default=20)
    
    # ============================================
    # TRADING PARAMETERS
    # ============================================
    trading_symbol: str = Field(default="BANKNIFTY")
    trading_exchange: str = Field(default="NFO")
    user_budget: float = Field(default=50000.0)
    strike_selection: str = Field(default="ATM")
    option_type: str = Field(default="CE")
    
    # ============================================
    # RISK MANAGEMENT
    # ============================================
    max_daily_profit: float = Field(default=5000.0)
    max_daily_loss: float = Field(default=3000.0)
    max_trades_per_day: int = Field(default=10)
    max_loss_per_trade: float = Field(default=1000.0)
    trailing_stop_loss_percent: float = Field(default=2.0)
    stop_loss_percent: float = Field(default=5.0)
    target_profit_percent: float = Field(default=10.0)
    
    no_trade_start_time: str = Field(default="09:15")
    no_trade_end_time: str = Field(default="09:30")
    no_trade_eod_time: str = Field(default="15:15")
    trading_start_time: str = Field(default="09:20")
    trading_end_time: str = Field(default="15:15")
    
    # ============================================
    # AI STRATEGY
    # ============================================
    ai_confidence_threshold: float = Field(default=0.7)
    acceptable_risk_levels: str = Field(default="LOW,MEDIUM")
    strategy_refresh_interval: int = Field(default=60)
    
    rsi_period: int = Field(default=14)
    rsi_overbought: int = Field(default=70)
    rsi_oversold: int = Field(default=30)
    ema_short: int = Field(default=9)
    ema_long: int = Field(default=21)
    supertrend_period: int = Field(default=10)
    supertrend_multiplier: int = Field(default=3)
    
    # ============================================
    # ORDER MANAGEMENT
    # ============================================
    default_order_type: str = Field(default="MARKET")
    order_retry_count: int = Field(default=3)
    order_retry_delay: int = Field(default=2)
    order_timeout: int = Field(default=30)
    paper_trading_slippage: float = Field(default=0.5)
    paper_trading_brokerage: float = Field(default=20.0)
    
    # ============================================
    # SECURITY
    # ============================================
    secret_key: str = Field(default="change_this_secret_key")
    algorithm: str = Field(default="HS256")
    access_token_expire_minutes: int = Field(default=60)
    admin_username: str = Field(default="admin")
    admin_password: str = Field(default="change_this_password")
    encryption_key: str = Field(default="")
    
    # ============================================
    # APPLICATION
    # ============================================
    app_host: str = Field(default="0.0.0.0")
    app_port: int = Field(default=8000)
    debug: bool = Field(default=False)
    log_level: str = Field(default="INFO")
    environment: str = Field(default="production")
    
    # ============================================
    # MONITORING
    # ============================================
    enable_prometheus: bool = Field(default=True)
    enable_health_check: bool = Field(default=True)
    alert_email: str = Field(default="")
    enable_email_alerts: bool = Field(default=False)
    
    # ============================================
    # AUTO TRADING
    # ============================================
    enable_auto_trading: bool = Field(default=True)
    auto_trading_interval_minutes: int = Field(default=5)
    
    # ============================================
    # TIMEZONE
    # ============================================
    timezone: str = Field(default="Asia/Kolkata")
    
    @validator("trading_mode")
    def validate_trading_mode(cls, v):
        """Validate trading mode"""
        if v not in ["paper", "live"]:
            raise ValueError("trading_mode must be either 'paper' or 'live'")
        return v
    
    @validator("live_trading_enabled")
    def validate_live_trading(cls, v, values):
        """Additional validation for live trading"""
        if v and values.get("trading_mode") == "live":
            # This is live trading - ensure critical params are set
            if not values.get("kite_api_key") or not values.get("kite_access_token"):
                raise ValueError(
                    "Live trading requires kite_api_key and kite_access_token"
                )
        return v
    
    @property
    def is_live_trading(self) -> bool:
        """Check if system is in live trading mode"""
        return self.trading_mode == "live" and self.live_trading_enabled
    
    @property
    def is_paper_trading(self) -> bool:
        """Check if system is in paper trading mode"""
        return self.trading_mode == "paper" or not self.live_trading_enabled
    
    @property
    def acceptable_risk_levels_list(self) -> List[str]:
        """Get acceptable risk levels as list"""
        return [r.strip() for r in self.acceptable_risk_levels.split(",")]
    
    @property
    def tz(self):
        """Get timezone object"""
        return pytz.timezone(self.timezone)


# Global settings instance
settings = Settings()
