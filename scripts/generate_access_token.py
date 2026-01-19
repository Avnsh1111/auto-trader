#!/usr/bin/env python3
"""
Generate Kite Connect Access Token
Converts request token to access token
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from kiteconnect import KiteConnect

def generate_access_token():
    """Generate access token from request token"""
    
    print("=" * 60)
    print("Kite Connect - Access Token Generator")
    print("=" * 60)
    print()
    
    # Get API credentials
    api_key = input("Enter your KITE_API_KEY: ").strip()
    api_secret = input("Enter your KITE_API_SECRET: ").strip()
    request_token = input("Enter your request_token (from URL): ").strip()
    
    print()
    print("Generating access token...")
    print()
    
    try:
        # Initialize Kite Connect
        kite = KiteConnect(api_key=api_key)
        
        # Generate session
        data = kite.generate_session(request_token, api_secret=api_secret)
        
        # Extract access token
        access_token = data["access_token"]
        user_id = data["user_id"]
        
        print("✅ SUCCESS! Access token generated")
        print()
        print("=" * 60)
        print("COPY THESE TO YOUR .env FILE:")
        print("=" * 60)
        print()
        print(f"KITE_API_KEY={api_key}")
        print(f"KITE_API_SECRET={api_secret}")
        print(f"KITE_ACCESS_TOKEN={access_token}")
        print(f"KITE_USER_ID={user_id}")
        print()
        print("=" * 60)
        print()
        print("⚠️  IMPORTANT NOTES:")
        print("1. Access token expires at end of trading day")
        print("2. You'll need to generate a new one tomorrow")
        print("3. Keep these credentials secure!")
        print()
        
        # Test the token
        print("Testing connection...")
        kite.set_access_token(access_token)
        profile = kite.profile()
        print(f"✅ Connection successful! Logged in as: {profile['user_name']}")
        print()
        
        return access_token
        
    except Exception as e:
        print(f"❌ Error generating access token: {e}")
        print()
        print("Common issues:")
        print("1. Request token already used (can only use once)")
        print("2. Request token expired (valid for ~5 minutes)")
        print("3. Incorrect API key or secret")
        print("4. Get a new request token from: https://kite.zerodha.com/connect/login?api_key=YOUR_API_KEY")
        return None


if __name__ == "__main__":
    generate_access_token()
