"""
Zerodha Kite Connect API Client
Handles market data fetching and order placement
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from kiteconnect import KiteConnect
import pandas as pd
from app.config import settings

logger = logging.getLogger(__name__)


class KiteClient:
    """Wrapper for Kite Connect API with error handling"""
    
    def __init__(self):
        """Initialize Kite Connect client"""
        self.kite: Optional[KiteConnect] = None
        self.is_connected = False
        
        if settings.kite_api_key and settings.kite_access_token:
            try:
                self.kite = KiteConnect(api_key=settings.kite_api_key)
                self.kite.set_access_token(settings.kite_access_token)
                self.is_connected = True
                logger.info("Kite Connect initialized successfully")
            except Exception as e:
                logger.error(f"Failed to initialize Kite Connect: {e}")
                self.is_connected = False
    
    def get_profile(self) -> Dict[str, Any]:
        """Get user profile"""
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            return self.kite.profile()
        except Exception as e:
            logger.error(f"Failed to get profile: {e}")
            raise
    
    def get_ltp(self, exchange: str, tradingsymbol: str) -> float:
        """
        Get Last Traded Price for a symbol
        
        Args:
            exchange: Exchange (NSE, NFO, etc.)
            tradingsymbol: Trading symbol
            
        Returns:
            Last traded price
        """
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            instrument_token = f"{exchange}:{tradingsymbol}"
            ltp_data = self.kite.ltp([instrument_token])
            return ltp_data[instrument_token]["last_price"]
        except Exception as e:
            logger.error(f"Failed to get LTP for {tradingsymbol}: {e}")
            raise
    
    def get_quote(self, exchange: str, tradingsymbol: str) -> Dict[str, Any]:
        """
        Get full quote for a symbol
        
        Args:
            exchange: Exchange
            tradingsymbol: Trading symbol
            
        Returns:
            Quote data dictionary
        """
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            instrument_token = f"{exchange}:{tradingsymbol}"
            quote_data = self.kite.quote([instrument_token])
            return quote_data[instrument_token]
        except Exception as e:
            logger.error(f"Failed to get quote for {tradingsymbol}: {e}")
            raise
    
    def get_historical_data(
        self,
        instrument_token: int,
        from_date: datetime,
        to_date: datetime,
        interval: str = "5minute"
    ) -> pd.DataFrame:
        """
        Get historical OHLC data
        
        Args:
            instrument_token: Instrument token
            from_date: Start date
            to_date: End date
            interval: Candle interval (minute, 3minute, 5minute, 15minute, day)
            
        Returns:
            DataFrame with OHLC data
        """
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            data = self.kite.historical_data(
                instrument_token=instrument_token,
                from_date=from_date,
                to_date=to_date,
                interval=interval
            )
            
            df = pd.DataFrame(data)
            return df
        except Exception as e:
            logger.error(f"Failed to get historical data: {e}")
            raise
    
    def get_instruments(self, exchange: str = "NFO") -> pd.DataFrame:
        """
        Get all instruments for an exchange
        
        Args:
            exchange: Exchange name
            
        Returns:
            DataFrame with instrument details
        """
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            instruments = self.kite.instruments(exchange)
            df = pd.DataFrame(instruments)
            return df
        except Exception as e:
            logger.error(f"Failed to get instruments: {e}")
            raise
    
    def get_option_chain(self, symbol: str = "BANKNIFTY") -> pd.DataFrame:
        """
        Get option chain for a symbol
        
        Args:
            symbol: Symbol name (BANKNIFTY, NIFTY, etc.)
            
        Returns:
            DataFrame with option chain data
        """
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            # Get all NFO instruments
            instruments = self.get_instruments("NFO")
            
            # Filter for the symbol and options
            option_chain = instruments[
                (instruments['name'] == symbol) &
                (instruments['instrument_type'].isin(['CE', 'PE']))
            ].copy()
            
            return option_chain
        except Exception as e:
            logger.error(f"Failed to get option chain: {e}")
            raise
    
    def get_nearest_expiry(self, symbol: str = "BANKNIFTY") -> datetime:
        """
        Get nearest weekly expiry date for a symbol
        
        Args:
            symbol: Symbol name
            
        Returns:
            Nearest expiry datetime
        """
        try:
            option_chain = self.get_option_chain(symbol)
            
            # Get unique expiry dates and sort
            expiry_dates = sorted(option_chain['expiry'].unique())
            
            if not expiry_dates:
                raise Exception(f"No expiry dates found for {symbol}")
            
            # Return nearest expiry (first in sorted list)
            return expiry_dates[0]
        except Exception as e:
            logger.error(f"Failed to get nearest expiry: {e}")
            raise
    
    def get_atm_strike(self, symbol: str = "BANKNIFTY") -> float:
        """
        Get At-The-Money strike price
        
        Args:
            symbol: Symbol name
            
        Returns:
            ATM strike price
        """
        try:
            # Get current price of underlying
            # Bank Nifty is listed as "NIFTY BANK" on NSE
            nse_symbol = "NIFTY BANK" if symbol == "BANKNIFTY" else symbol
            ltp = self.get_ltp("NSE", nse_symbol)
            
            # Round to nearest 100 for Bank Nifty
            if symbol == "BANKNIFTY":
                strike_interval = 100
            elif symbol == "NIFTY":
                strike_interval = 50
            else:
                strike_interval = 100
            
            atm_strike = round(ltp / strike_interval) * strike_interval
            return atm_strike
        except Exception as e:
            logger.error(f"Failed to get ATM strike: {e}")
            raise
    
    def get_option_instrument(
        self,
        symbol: str,
        strike: float,
        option_type: str,
        expiry: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get option instrument details
        
        Args:
            symbol: Symbol name
            strike: Strike price
            option_type: CE or PE
            expiry: Expiry date (if None, uses nearest expiry)
            
        Returns:
            Dictionary with instrument details
        """
        try:
            option_chain = self.get_option_chain(symbol)
            
            if expiry is None:
                expiry = self.get_nearest_expiry(symbol)
            
            # Filter for specific option
            option = option_chain[
                (option_chain['strike'] == strike) &
                (option_chain['instrument_type'] == option_type) &
                (option_chain['expiry'] == expiry)
            ]
            
            if option.empty:
                raise Exception(
                    f"No instrument found for {symbol} {strike} {option_type} expiry {expiry}"
                )
            
            return option.iloc[0].to_dict()
        except Exception as e:
            logger.error(f"Failed to get option instrument: {e}")
            raise
    
    def place_order(
        self,
        tradingsymbol: str,
        exchange: str,
        transaction_type: str,
        quantity: int,
        order_type: str = "MARKET",
        product: str = "MIS",
        price: Optional[float] = None,
        trigger_price: Optional[float] = None,
        validity: str = "DAY"
    ) -> str:
        """
        Place an order
        
        Args:
            tradingsymbol: Trading symbol
            exchange: Exchange
            transaction_type: BUY or SELL
            quantity: Quantity
            order_type: MARKET, LIMIT, SL, SL-M
            product: CNC, MIS, NRML
            price: Limit price (for LIMIT orders)
            trigger_price: Trigger price (for SL orders)
            validity: DAY or IOC
            
        Returns:
            Order ID
        """
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            # Safety check for live trading
            if settings.is_live_trading:
                logger.warning(f"LIVE ORDER: {transaction_type} {quantity} {tradingsymbol}")
            
            order_params = {
                "tradingsymbol": tradingsymbol,
                "exchange": exchange,
                "transaction_type": transaction_type,
                "quantity": quantity,
                "order_type": order_type,
                "product": product,
                "validity": validity,
            }
            
            if price:
                order_params["price"] = price
            if trigger_price:
                order_params["trigger_price"] = trigger_price
            
            order_id = self.kite.place_order(
                variety=self.kite.VARIETY_REGULAR,
                **order_params
            )
            
            logger.info(f"Order placed successfully: {order_id}")
            return order_id
        except Exception as e:
            logger.error(f"Failed to place order: {e}")
            raise
    
    def modify_order(
        self,
        order_id: str,
        quantity: Optional[int] = None,
        price: Optional[float] = None,
        trigger_price: Optional[float] = None,
        order_type: Optional[str] = None
    ) -> str:
        """Modify an existing order"""
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            modify_params = {}
            if quantity:
                modify_params["quantity"] = quantity
            if price:
                modify_params["price"] = price
            if trigger_price:
                modify_params["trigger_price"] = trigger_price
            if order_type:
                modify_params["order_type"] = order_type
            
            result = self.kite.modify_order(
                variety=self.kite.VARIETY_REGULAR,
                order_id=order_id,
                **modify_params
            )
            
            logger.info(f"Order modified successfully: {order_id}")
            return result
        except Exception as e:
            logger.error(f"Failed to modify order: {e}")
            raise
    
    def cancel_order(self, order_id: str, variety: str = "regular") -> str:
        """Cancel an order"""
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            result = self.kite.cancel_order(
                variety=variety,
                order_id=order_id
            )
            
            logger.info(f"Order cancelled successfully: {order_id}")
            return result
        except Exception as e:
            logger.error(f"Failed to cancel order: {e}")
            raise
    
    def get_orders(self) -> List[Dict[str, Any]]:
        """Get all orders for the day"""
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            return self.kite.orders()
        except Exception as e:
            logger.error(f"Failed to get orders: {e}")
            raise
    
    def get_order_history(self, order_id: str) -> List[Dict[str, Any]]:
        """Get order history"""
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            return self.kite.order_history(order_id)
        except Exception as e:
            logger.error(f"Failed to get order history: {e}")
            raise
    
    def get_positions(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get current positions"""
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            return self.kite.positions()
        except Exception as e:
            logger.error(f"Failed to get positions: {e}")
            raise
    
    def get_margins(self) -> Dict[str, Any]:
        """Get account margins"""
        try:
            if not self.is_connected:
                raise Exception("Kite client not connected")
            
            return self.kite.margins()
        except Exception as e:
            logger.error(f"Failed to get margins: {e}")
            raise


# Global Kite client instance
kite_client = KiteClient()
