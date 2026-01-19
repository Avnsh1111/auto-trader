"""
WebSocket Manager for Real-Time Dashboard Updates
Broadcasts trading activity to connected clients
"""

import json
import logging
from typing import List
from fastapi import WebSocket
from datetime import datetime
from app.config import settings

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages WebSocket connections and broadcasts messages"""
    
    def __init__(self):
        """Initialize WebSocket manager"""
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")
        
        # Send welcome message
        await self.send_personal_message({
            "type": "connected",
            "message": "Connected to trading system",
            "timestamp": datetime.now(settings.tz).isoformat()
        }, websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send message to specific client"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients"""
        # Add timestamp if not present
        if "timestamp" not in message:
            message["timestamp"] = datetime.now(settings.tz).isoformat()
        
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for connection in disconnected:
            self.disconnect(connection)
    
    async def broadcast_log(self, level: str, message: str, data: dict = None):
        """Broadcast log message"""
        await self.broadcast({
            "type": "log",
            "level": level,
            "message": message,
            "data": data or {}
        })
    
    async def broadcast_trade_event(self, event_type: str, trade_data: dict):
        """Broadcast trade event"""
        await self.broadcast({
            "type": "trade_event",
            "event": event_type,
            "data": trade_data
        })
    
    async def broadcast_scheduler_event(self, event: str, data: dict = None):
        """Broadcast scheduler event"""
        await self.broadcast({
            "type": "scheduler",
            "event": event,
            "data": data or {}
        })
    
    async def broadcast_ai_signal(self, signal: dict):
        """Broadcast AI signal"""
        await self.broadcast({
            "type": "ai_signal",
            "data": signal
        })
    
    async def broadcast_system_status(self, status: dict):
        """Broadcast system status update"""
        await self.broadcast({
            "type": "system_status",
            "data": status
        })


# Global WebSocket manager instance
ws_manager = WebSocketManager()
