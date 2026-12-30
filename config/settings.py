import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
API_PORT = int(os.getenv('API_PORT', 5000))
API_HOST = os.getenv('API_HOST', '0.0.0.0')
DEBUG_MODE = os.getenv('DEBUG', 'False').lower() == 'true'
SECRET_API_KEY = os.getenv('SECRET_API_KEY', 'your-secret-key-here')

# LLM Configuration
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
MODEL_NAME = os.getenv('MODEL_NAME', 'gpt-3.5-turbo')
MAX_TOKENS = int(os.getenv('MAX_TOKENS', 500))
TEMPERATURE = float(os.getenv('TEMPERATURE', 0.7))

# Scam Detection Configuration
SCAM_DETECTION_THRESHOLD = float(os.getenv('SCAM_DETECTION_THRESHOLD', 0.7))
MAX_CONVERSATION_TURNS = int(os.getenv('MAX_CONVERSATION_TURNS', 50))
CONVERSATION_TIMEOUT = int(os.getenv('CONVERSATION_TIMEOUT', 3600))

# Intelligence Extraction Patterns
BANK_ACCOUNT_PATTERN = r'\b[0-9]{9,18}\b'
UPI_PATTERN = r'\b[\w.-]+@[\w.-]+\b'
PHISHING_URL_PATTERN = r'https?://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z0-9]{2,}'

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'honeypot.log')
