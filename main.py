#!/usr/bin/env python3
"""
Main entry point for HoneyPot Agentic System
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

from app.api import app

if __name__ == '__main__':
    from config.settings import API_HOST, API_PORT, DEBUG_MODE
    
    print("="*60)
    print("HoneyPot Agentic System")
    print("="*60)
    print(f"Starting API on {API_HOST}:{API_PORT}")
    print(f"Debug Mode: {DEBUG_MODE}")
    print("="*60)
    
    app.run(host=API_HOST, port=API_PORT, debug=DEBUG_MODE)
