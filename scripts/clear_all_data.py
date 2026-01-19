#!/usr/bin/env python3
"""
Clear All Trading Data
Removes all trades, daily stats, and logs from the database
Keeps users intact
"""

import sys
import os
import asyncio

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import AsyncSessionLocal
from app.models import Trade, DailyStats, Log
from sqlalchemy import delete


async def clear_all_data():
    """Clear all trading data from database"""
    
    print("=" * 60)
    print("⚠️  CLEAR ALL TRADING DATA")
    print("=" * 60)
    print()
    print("This will DELETE:")
    print("  - All trades (open and closed)")
    print("  - All daily statistics")
    print("  - All system logs")
    print()
    print("This will KEEP:")
    print("  - User accounts")
    print("  - User settings")
    print()
    
    # Ask for confirmation
    confirm = input("Are you sure you want to clear ALL data? (yes/no): ").strip().lower()
    
    if confirm != "yes":
        print("\n❌ Operation cancelled")
        return
    
    print("\n🗑️  Clearing all data...")
    print()
    
    async with AsyncSessionLocal() as db:
        try:
            # Count records before deletion
            from sqlalchemy import select, func
            
            trades_count = await db.scalar(select(func.count()).select_from(Trade))
            stats_count = await db.scalar(select(func.count()).select_from(DailyStats))
            logs_count = await db.scalar(select(func.count()).select_from(Log))
            
            print(f"📊 Current data:")
            print(f"   - Trades: {trades_count}")
            print(f"   - Daily Stats: {stats_count}")
            print(f"   - Logs: {logs_count}")
            print()
            
            # Delete all trades
            print("🗑️  Deleting trades...")
            await db.execute(delete(Trade))
            print("   ✓ Trades deleted")
            
            # Delete all daily stats
            print("🗑️  Deleting daily stats...")
            await db.execute(delete(DailyStats))
            print("   ✓ Daily stats deleted")
            
            # Delete all logs
            print("🗑️  Deleting logs...")
            await db.execute(delete(Log))
            print("   ✓ Logs deleted")
            
            # Commit changes
            await db.commit()
            
            print()
            print("=" * 60)
            print("✅ ALL DATA CLEARED SUCCESSFULLY!")
            print("=" * 60)
            print()
            print(f"Deleted:")
            print(f"  ✓ {trades_count} trades")
            print(f"  ✓ {stats_count} daily stats records")
            print(f"  ✓ {logs_count} log entries")
            print()
            print("🎯 Database is now clean and ready for fresh trading!")
            print()
            
        except Exception as e:
            print(f"\n❌ Error clearing data: {e}")
            await db.rollback()
            sys.exit(1)


async def clear_trades_only():
    """Clear only trades, keep stats and logs"""
    
    print("=" * 60)
    print("⚠️  CLEAR TRADES ONLY")
    print("=" * 60)
    print()
    print("This will DELETE:")
    print("  - All trades (open and closed)")
    print()
    print("This will KEEP:")
    print("  - User accounts")
    print("  - Daily statistics")
    print("  - System logs")
    print()
    
    confirm = input("Clear trades only? (yes/no): ").strip().lower()
    
    if confirm != "yes":
        print("\n❌ Operation cancelled")
        return
    
    async with AsyncSessionLocal() as db:
        try:
            from sqlalchemy import select, func
            trades_count = await db.scalar(select(func.count()).select_from(Trade))
            
            print(f"\n🗑️  Deleting {trades_count} trades...")
            await db.execute(delete(Trade))
            await db.commit()
            
            print("✅ Trades cleared successfully!")
            print(f"   Deleted: {trades_count} trades")
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            await db.rollback()


async def reset_daily_stats():
    """Reset daily statistics to zero"""
    
    print("=" * 60)
    print("⚠️  RESET DAILY STATISTICS")
    print("=" * 60)
    print()
    print("This will RESET to zero:")
    print("  - Daily profit/loss")
    print("  - Trade counts")
    print("  - Win/loss records")
    print()
    
    confirm = input("Reset daily stats? (yes/no): ").strip().lower()
    
    if confirm != "yes":
        print("\n❌ Operation cancelled")
        return
    
    async with AsyncSessionLocal() as db:
        try:
            from sqlalchemy import select, func
            stats_count = await db.scalar(select(func.count()).select_from(DailyStats))
            
            print(f"\n🗑️  Deleting {stats_count} daily stats records...")
            await db.execute(delete(DailyStats))
            await db.commit()
            
            print("✅ Daily stats reset successfully!")
            print(f"   Deleted: {stats_count} records")
            
        except Exception as e:
            print(f"\n❌ Error: {e}")
            await db.rollback()


def show_menu():
    """Show menu options"""
    print()
    print("=" * 60)
    print("🗑️  DATABASE CLEANUP UTILITY")
    print("=" * 60)
    print()
    print("Choose an option:")
    print()
    print("1. Clear ALL data (trades + stats + logs)")
    print("2. Clear trades only (keep stats and logs)")
    print("3. Reset daily statistics only")
    print("4. Exit")
    print()
    
    choice = input("Enter your choice (1-4): ").strip()
    return choice


async def main():
    """Main function"""
    while True:
        choice = show_menu()
        
        if choice == "1":
            await clear_all_data()
            break
        elif choice == "2":
            await clear_trades_only()
            break
        elif choice == "3":
            await reset_daily_stats()
            break
        elif choice == "4":
            print("\n👋 Goodbye!")
            break
        else:
            print("\n❌ Invalid choice. Please try again.")


if __name__ == "__main__":
    asyncio.run(main())
