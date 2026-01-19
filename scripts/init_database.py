#!/usr/bin/env python3
"""
Initialize Database
Creates tables and default user
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import asyncio
from app.database import engine, AsyncSessionLocal
from app.models.base import Base
from app.models import User
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def init_database():
    """Initialize database with tables and default data"""
    
    logger.info("=" * 60)
    logger.info("Initializing Database")
    logger.info("=" * 60)
    
    try:
        # Create all tables
        logger.info("Creating database tables...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("✓ Tables created successfully")
        
        # Create default user if not exists
        logger.info("\nChecking for default user...")
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select
            result = await db.execute(select(User).where(User.id == 1))
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                logger.info(f"✓ User already exists: {existing_user.name} (ID: {existing_user.id})")
                logger.info(f"  Budget: ₹{existing_user.budget}")
                logger.info(f"  Mode: {existing_user.mode}")
            else:
                logger.info("Creating default user...")
                user = User(
                    name='Default Trader',
                    email='trader@example.com',
                    budget=settings.user_budget,
                    mode=settings.trading_mode,
                    is_active=True,
                    is_admin=True
                )
                db.add(user)
                await db.commit()
                await db.refresh(user)
                logger.info(f"✓ User created: {user.name} (ID: {user.id})")
                logger.info(f"  Email: {user.email}")
                logger.info(f"  Budget: ₹{user.budget}")
                logger.info(f"  Mode: {user.mode}")
        
        # Close engine
        await engine.dispose()
        
        logger.info("\n" + "=" * 60)
        logger.info("✅ Database initialization complete!")
        logger.info("=" * 60)
        logger.info("\nYou can now start the trading system:")
        logger.info("  venv/bin/python -m uvicorn app.main:app --reload")
        logger.info("\nOr run automated trading:")
        logger.info("  venv/bin/python scripts/start_paper.py")
        
        return True
        
    except Exception as e:
        logger.error(f"\n❌ Database initialization failed: {e}")
        logger.error("\nPlease check:")
        logger.error("  1. PostgreSQL is running (docker-compose ps)")
        logger.error("  2. Database credentials in .env are correct")
        logger.error("  3. Database URL format is correct")
        return False


def main():
    """Main function"""
    try:
        success = asyncio.run(init_database())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("\nInitialization cancelled by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\nUnexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
