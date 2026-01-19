"""
API Routes for the trading system
"""

from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import List, Dict, Any
from datetime import date, datetime
from app.database import get_db
from app.models import User, Trade, DailyStats, Log
from app.services.trading_service import trading_service
from app.core.risk_manager import risk_manager
from app.config import settings
from app.websocket_manager import ws_manager
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


# ============================================
# WEBSOCKET
# ============================================

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await ws_manager.connect(websocket)
    try:
        while True:
            # Keep connection alive and receive any client messages
            data = await websocket.receive_text()
            # Echo back for heartbeat
            await websocket.send_json({"type": "heartbeat", "data": "pong"})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect(websocket)


# ============================================
# SYSTEM & HEALTH
# ============================================

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "mode": settings.trading_mode,
        "live_enabled": settings.live_trading_enabled,
        "timestamp": datetime.now(settings.tz).isoformat()
    }


@router.get("/system/status")
async def system_status(db: AsyncSession = Depends(get_db)):
    """Get system status and configuration"""
    try:
        # Get today's stats
        today = date.today()
        result = await db.execute(
            select(DailyStats).where(DailyStats.date == today)
        )
        stats = result.scalar_one_or_none()
        
        return {
            "mode": settings.trading_mode,
            "live_trading_enabled": settings.live_trading_enabled,
            "is_trading_stopped": risk_manager.is_trading_stopped,
            "stop_reason": risk_manager.stop_reason,
            "trading_time": trading_service.strategy.is_trading_time(),
            "no_trade_zone": trading_service.strategy.is_no_trade_zone(),
            "kite_connected": trading_service.kite.is_connected,
            "daily_stats": {
                "total_trades": stats.total_trades if stats else 0,
                "net_pnl": stats.net_pnl if stats else 0.0,
                "is_stopped": stats.is_stopped if stats else "active",
                "stopped_reason": stats.stopped_reason if stats else None
            } if stats else None,
            "limits": {
                "max_daily_profit": settings.max_daily_profit,
                "max_daily_loss": settings.max_daily_loss,
                "max_trades_per_day": settings.max_trades_per_day
            }
        }
    except Exception as e:
        logger.error(f"Failed to get system status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/system/scheduler/status")
async def get_scheduler_status():
    """Get automated scheduler status"""
    try:
        from app.scheduler import scheduler
        status_info = scheduler.get_status()
        return {
            "success": True,
            "scheduler": status_info,
            "enabled": settings.enable_auto_trading,
            "interval_minutes": settings.auto_trading_interval_minutes
        }
    except Exception as e:
        logger.error(f"Failed to get scheduler status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/system/scheduler/start")
async def start_scheduler():
    """Start automated trading scheduler"""
    try:
        from app.scheduler import scheduler
        
        if scheduler.is_running:
            return {
                "success": False,
                "message": "Scheduler is already running"
            }
        
        scheduler.start()
        return {
            "success": True,
            "message": f"Scheduler started - will run every {settings.auto_trading_interval_minutes} minutes",
            "status": scheduler.get_status()
        }
    except Exception as e:
        logger.error(f"Failed to start scheduler: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/system/scheduler/stop")
async def stop_scheduler():
    """Stop automated trading scheduler"""
    try:
        from app.scheduler import scheduler
        
        if not scheduler.is_running:
            return {
                "success": False,
                "message": "Scheduler is not running"
            }
        
        scheduler.stop()
        return {
            "success": True,
            "message": "Scheduler stopped",
            "status": scheduler.get_status()
        }
    except Exception as e:
        logger.error(f"Failed to stop scheduler: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# TRADING OPERATIONS
# ============================================

@router.post("/trading/execute")
async def execute_trade(
    user_id: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Execute one trading cycle"""
    try:
        # Broadcast start
        await ws_manager.broadcast_log("info", "🎯 Manual trade execution requested")
        
        result = await trading_service.execute_trading_cycle(db, user_id)
        
        if not result["success"]:
            # Broadcast failure
            reason = result["reason"]
            signal = result.get("signal", {})
            
            await ws_manager.broadcast_log("warning", f"⏸️ No trade: {reason}", {
                "stage": result.get("stage"),
                "signal": signal
            })
            
            # Broadcast AI signal if available
            if signal:
                await ws_manager.broadcast_ai_signal(signal)
            
            return {
                "success": False,
                "message": result["reason"],
                "stage": result.get("stage"),
                "signal": signal
            }
        
        # Broadcast success
        await ws_manager.broadcast_trade_event("trade_executed", {
            "trade_id": result["trade_id"],
            "signal": result["signal"],
            "details": result["trade_details"]
        })
        
        return {
            "success": True,
            "message": "Trade executed successfully",
            "trade_id": result["trade_id"],
            "signal": result["signal"],
            "trade_details": result["trade_details"]
        }
        
    except Exception as e:
        logger.error(f"Trade execution failed: {e}")
        await ws_manager.broadcast_log("error", f"❌ Trade execution failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/trading/monitor")
async def monitor_trades(
    user_id: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Monitor open trades for stop loss and target"""
    try:
        # Broadcast start
        await ws_manager.broadcast_log("info", "📊 Manual monitor requested")
        
        result = await trading_service.monitor_open_trades(db, user_id)
        
        # Broadcast result
        if result.get("success"):
            closed = result.get("closed_trades", [])
            if closed:
                await ws_manager.broadcast_trade_event("position_closed", {
                    "count": len(closed),
                    "trade_ids": closed
                })
            else:
                await ws_manager.broadcast_log("info", "📈 All positions continue - no exit signals")
        else:
            await ws_manager.broadcast_log("info", result.get("message", "No open trades to monitor"))
        
        return result
    except Exception as e:
        logger.error(f"Trade monitoring failed: {e}")
        await ws_manager.broadcast_log("error", f"❌ Monitoring failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/trading/close/{trade_id}")
async def close_trade(
    trade_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Manually close a trade"""
    try:
        # Get trade
        result = await db.execute(
            select(Trade).where(Trade.id == trade_id)
        )
        trade = result.scalar_one_or_none()
        
        if not trade:
            raise HTTPException(status_code=404, detail="Trade not found")
        
        if trade.status != "open":
            raise HTTPException(status_code=400, detail="Trade is not open")
        
        # Close trade
        success = await trading_service.orders.close_trade(db, trade)
        
        if success:
            # Update daily stats
            await risk_manager.update_daily_stats(db, trade.user_id, trade)
            
            return {
                "success": True,
                "message": "Trade closed successfully",
                "trade_id": trade.id,
                "pnl": trade.net_pnl
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to close trade")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to close trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# DATA QUERIES
# ============================================

@router.get("/trades")
async def get_trades(
    limit: int = 50,
    status: str = None,
    db: AsyncSession = Depends(get_db)
):
    """Get trades with optional filtering"""
    try:
        query = select(Trade).order_by(desc(Trade.created_at))
        
        if status:
            query = query.where(Trade.status == status)
        
        query = query.limit(limit)
        
        result = await db.execute(query)
        trades = result.scalars().all()
        
        return {
            "success": True,
            "count": len(trades),
            "trades": [
                {
                    "id": t.id,
                    "symbol": t.symbol,
                    "strike": t.strike,
                    "option_type": t.option_type,
                    "trade_type": t.trade_type,
                    "quantity": t.quantity,
                    "entry_price": t.entry_price,
                    "exit_price": t.exit_price,
                    "net_pnl": t.net_pnl,
                    "status": t.status,
                    "mode": t.mode,
                    "entry_time": t.entry_time.isoformat() if t.entry_time else None,
                    "exit_time": t.exit_time.isoformat() if t.exit_time else None,
                    "ai_confidence": t.ai_confidence,
                    "ai_risk_level": t.ai_risk_level
                }
                for t in trades
            ]
        }
    except Exception as e:
        logger.error(f"Failed to get trades: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trades/{trade_id}")
async def get_trade(
    trade_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get detailed trade information"""
    try:
        result = await db.execute(
            select(Trade).where(Trade.id == trade_id)
        )
        trade = result.scalar_one_or_none()
        
        if not trade:
            raise HTTPException(status_code=404, detail="Trade not found")
        
        return {
            "success": True,
            "trade": {
                "id": trade.id,
                "symbol": trade.symbol,
                "strike": trade.strike,
                "expiry": trade.expiry.isoformat() if trade.expiry else None,
                "option_type": trade.option_type,
                "trade_type": trade.trade_type,
                "quantity": trade.quantity,
                "lot_size": trade.lot_size,
                "entry_price": trade.entry_price,
                "exit_price": trade.exit_price,
                "gross_pnl": trade.gross_pnl,
                "brokerage": trade.brokerage,
                "net_pnl": trade.net_pnl,
                "status": trade.status,
                "mode": trade.mode,
                "entry_time": trade.entry_time.isoformat() if trade.entry_time else None,
                "exit_time": trade.exit_time.isoformat() if trade.exit_time else None,
                "ai_confidence": trade.ai_confidence,
                "ai_reason": trade.ai_reason,
                "ai_risk_level": trade.ai_risk_level,
                "stop_loss": trade.stop_loss,
                "target": trade.target,
                "notes": trade.notes
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/daily")
async def get_daily_stats(
    days: int = 7,
    db: AsyncSession = Depends(get_db)
):
    """Get daily statistics"""
    try:
        result = await db.execute(
            select(DailyStats)
            .order_by(desc(DailyStats.date))
            .limit(days)
        )
        stats = result.scalars().all()
        
        return {
            "success": True,
            "count": len(stats),
            "stats": [
                {
                    "date": s.date.isoformat(),
                    "total_trades": s.total_trades,
                    "winning_trades": s.winning_trades,
                    "losing_trades": s.losing_trades,
                    "gross_pnl": s.gross_pnl,
                    "net_pnl": s.net_pnl,
                    "max_drawdown": s.max_drawdown,
                    "win_rate": s.win_rate,
                    "mode": s.mode,
                    "is_stopped": s.is_stopped,
                    "stopped_reason": s.stopped_reason
                }
                for s in stats
            ]
        }
    except Exception as e:
        logger.error(f"Failed to get daily stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/today")
async def get_today_stats(
    user_id: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Get today's statistics"""
    try:
        stats = await risk_manager.get_daily_stats(db, user_id)
        
        if not stats:
            return {
                "success": True,
                "stats": None,
                "message": "No stats for today"
            }
        
        return {
            "success": True,
            "stats": {
                "date": stats.date.isoformat(),
                "total_trades": stats.total_trades,
                "winning_trades": stats.winning_trades,
                "losing_trades": stats.losing_trades,
                "gross_pnl": stats.gross_pnl,
                "net_pnl": stats.net_pnl,
                "max_drawdown": stats.max_drawdown,
                "max_profit": stats.max_profit,
                "win_rate": stats.win_rate,
                "mode": stats.mode,
                "is_stopped": stats.is_stopped,
                "stopped_reason": stats.stopped_reason,
                "stopped_at": stats.stopped_at
            }
        }
    except Exception as e:
        logger.error(f"Failed to get today's stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/logs")
async def get_logs(
    level: str = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Get system logs"""
    try:
        query = select(Log).order_by(desc(Log.created_at))
        
        if level:
            query = query.where(Log.level == level.upper())
        
        query = query.limit(limit)
        
        result = await db.execute(query)
        logs = result.scalars().all()
        
        return {
            "success": True,
            "count": len(logs),
            "logs": [
                {
                    "id": log.id,
                    "level": log.level,
                    "message": log.message,
                    "module": log.module,
                    "created_at": log.created_at.isoformat()
                }
                for log in logs
            ]
        }
    except Exception as e:
        logger.error(f"Failed to get logs: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# EMERGENCY CONTROLS
# ============================================

@router.post("/emergency/stop")
async def emergency_stop(
    user_id: int = 1,
    db: AsyncSession = Depends(get_db)
):
    """Emergency stop - halt all trading"""
    try:
        # Broadcast emergency stop
        await ws_manager.broadcast_log("error", "🛑 EMERGENCY STOP ACTIVATED!")
        
        stats = await risk_manager.get_daily_stats(db, user_id)
        
        if stats:
            await risk_manager._stop_trading(
                db, stats, "stopped_manual", "Manual emergency stop"
            )
        
        await ws_manager.broadcast_system_status({
            "status": "stopped",
            "reason": "Manual emergency stop"
        })
        
        return {
            "success": True,
            "message": "Trading stopped via emergency stop"
        }
    except Exception as e:
        logger.error(f"Emergency stop failed: {e}")
        await ws_manager.broadcast_log("error", f"❌ Emergency stop failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
