"""
Configuration for pytest
"""
import pytest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(__file__))

@pytest.fixture(scope="session")
def app():
    """Create and configure app for testing."""
    from app.api import app as flask_app
    flask_app.config['TESTING'] = True
    return flask_app

@pytest.fixture
def test_client(app):
    """Create test client."""
    return app.test_client()
