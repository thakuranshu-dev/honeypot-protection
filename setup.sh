#!/bin/bash
# Deployment script for HoneyPot Agentic System

set -e

echo "=================================="
echo "HoneyPot Agentic System Setup"
echo "=================================="

# Check Python version
python_version=$(python3 --version | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Copy environment file
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env with your configuration (especially OPENAI_API_KEY)"
fi

# Create logs directory
mkdir -p logs

# Run tests
echo "Running tests..."
pytest test_honeypot.py -v --tb=short || echo "Some tests failed, but continuing..."

echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "Next steps:"
echo "1. Edit .env file with your settings"
echo "2. Run: python main.py (for development)"
echo "   Or: gunicorn --bind 0.0.0.0:5000 wsgi:application (for production)"
echo "3. Test with: python test_mock_scammer.py"
echo ""
