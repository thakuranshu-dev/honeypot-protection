"""
Production deployment configuration using Gunicorn
"""
import os
import sys

# Add project to path
sys.path.insert(0, os.path.dirname(__file__))

from app.api import app

# Gunicorn will use this as the application
application = app

if __name__ == '__main__':
    # For local testing
    app.run()
