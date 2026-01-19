"""
Main FastAPI Application
AI-Driven Auto Trading System for Bank Nifty
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import init_db, close_db
from app.api.routes import router
import os

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trading_system.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan event handler"""
    # Startup
    logger.info("=" * 60)
    logger.info("Starting AI-Driven Auto Trading System")
    logger.info(f"Mode: {settings.trading_mode.upper()}")
    logger.info(f"Live Trading: {'ENABLED' if settings.is_live_trading else 'DISABLED'}")
    logger.info(f"Auto Trading: {'ENABLED' if settings.enable_auto_trading else 'DISABLED'}")
    logger.info("=" * 60)
    
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    # Initialize database
    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
    
    # Start automated trading scheduler if enabled
    if settings.enable_auto_trading:
        try:
            from app.scheduler import scheduler
            scheduler.start()
            logger.info(f"✅ Auto-trading scheduler started (every {settings.auto_trading_interval_minutes} minutes)")
        except Exception as e:
            logger.error(f"❌ Failed to start scheduler: {e}")
    else:
        logger.info("⏸️  Auto-trading scheduler disabled (manual mode)")
    
    yield
    
    # Shutdown
    logger.info("Shutting down trading system...")
    
    # Stop scheduler
    if settings.enable_auto_trading:
        try:
            from app.scheduler import scheduler
            scheduler.stop()
            logger.info("✅ Scheduler stopped")
        except Exception as e:
            logger.error(f"❌ Failed to stop scheduler: {e}")
    
    await close_db()


# Create FastAPI app
app = FastAPI(
    title="AI-Driven Auto Trading System",
    description="Production-ready auto-trading system for Bank Nifty",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api", tags=["api"])

# Serve static files for dashboard
if os.path.exists("app/dashboard/static"):
    app.mount("/static", StaticFiles(directory="app/dashboard/static"), name="static")


# ============================================
# DASHBOARD ROUTES
# ============================================

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    """Serve dashboard HTML"""
    dashboard_path = "app/dashboard/index.html"
    
    if os.path.exists(dashboard_path):
        return FileResponse(dashboard_path)
    else:
        return HTMLResponse(content="""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Trading System Dashboard</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 20px;
                    background: #f5f5f5;
                }
                .card {
                    background: white;
                    padding: 20px;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                    margin-bottom: 20px;
                }
                h1 { color: #333; }
                .status { padding: 10px; border-radius: 4px; margin: 10px 0; }
                .status.paper { background: #e3f2fd; color: #1976d2; }
                .status.live { background: #ffebee; color: #c62828; }
                a { color: #1976d2; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <div class="card">
                <h1>🤖 AI-Driven Auto Trading System</h1>
                <div class="status """ + ('paper' if settings.is_paper_trading else 'live') + """">
                    <strong>Mode:</strong> """ + settings.trading_mode.upper() + """
                    """ + ('⚠️ LIVE TRADING ENABLED' if settings.is_live_trading else '✓ Paper Trading') + """
                </div>
            </div>
            
            <div class="card">
                <h2>📊 Quick Links</h2>
                <ul>
                    <li><a href="/docs">API Documentation</a></li>
                    <li><a href="/api/health">Health Check</a></li>
                    <li><a href="/api/system/status">System Status</a></li>
                    <li><a href="/api/stats/today">Today's Stats</a></li>
                    <li><a href="/api/trades?limit=10">Recent Trades</a></li>
                </ul>
            </div>
            
            <div class="card">
                <h2>⚡ Actions</h2>
                <p>Use the API endpoints to:</p>
                <ul>
                    <li><code>POST /api/trading/execute</code> - Execute trading cycle</li>
                    <li><code>POST /api/trading/monitor</code> - Monitor open trades</li>
                    <li><code>POST /api/emergency/stop</code> - Emergency stop</li>
                </ul>
            </div>
            
            <div class="card">
                <h2>📝 Notes</h2>
                <p>For full dashboard with real-time updates, check <code>app/dashboard/index.html</code></p>
                <p>To switch modes, update the <code>.env</code> file and restart the server.</p>
            </div>
        </body>
        </html>
        """)


@app.get("/favicon.ico")
async def favicon():
    """Serve favicon"""
    return FileResponse("app/dashboard/static/favicon.ico") if os.path.exists("app/dashboard/static/favicon.ico") else HTMLResponse(content="")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.debug
    )
