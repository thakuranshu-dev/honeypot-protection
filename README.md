# HoneyPot Agentic System

An AI-powered Agentic Honey-Pot system that detects scam messages and autonomously engages scammers to extract actionable intelligence such as bank account details, UPI IDs, and phishing links through multi-turn conversations.

## Features

- **Scam Detection**: Advanced scam intent detection using keyword analysis and pattern matching
- **Autonomous Agent**: AI-powered agent that maintains believable conversations with scammers
- **Intelligence Extraction**: Automatic extraction of bank accounts, UPI IDs, phishing URLs, and other sensitive data
- **Multi-turn Conversations**: Support for extended conversations with conversation history management
- **Engagement Metrics**: Track conversation progress, duration, and intelligence quality
- **API-based**: RESTful API endpoint for easy integration
- **Security**: API key authentication for all endpoints
- **Scalable**: Designed for production deployment with Gunicorn and Docker

## Project Structure

```
HoneyPot/
├── app/
│   ├── __init__.py
│   ├── api.py                  # Main Flask API application
│   └── conversation_manager.py # Conversation state management
├── config/
│   ├── __init__.py
│   └── settings.py             # Configuration settings
├── models/
│   └── schemas.py              # Pydantic data models
├── utils/
│   ├── __init__.py
│   ├── scam_detector.py        # Scam detection logic
│   ├── agent_manager.py        # Autonomous agent management
│   └── intelligence_extractor.py # Intelligence extraction
├── main.py                     # Entry point
├── wsgi.py                     # WSGI application for Gunicorn
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── test_honeypot.py            # Unit tests
├── test_mock_scammer.py        # Integration tests with mock scenarios
└── README.md                   # This file
```

## Installation

### Prerequisites

- Python 3.8+
- OpenAI API Key (for LLM-based agent)
- pip or conda

### Setup

1. **Clone or create the project**:
   ```bash
   cd /home/thakuranshu/Desktop/HoneyPot
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

## Configuration

Edit `.env` file with your settings:

```env
# API Configuration
API_PORT=5000
API_HOST=0.0.0.0
DEBUG=False
SECRET_API_KEY=your-secret-api-key-change-me

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here
MODEL_NAME=gpt-3.5-turbo
MAX_TOKENS=500
TEMPERATURE=0.7

# Scam Detection
SCAM_DETECTION_THRESHOLD=0.65

# Conversation Settings
MAX_CONVERSATION_TURNS=50
CONVERSATION_TIMEOUT=3600

# Logging
LOG_LEVEL=INFO
LOG_FILE=honeypot.log
```

## Running the Application

### Development Mode

```bash
python main.py
```

The API will be available at `http://localhost:5000`

### Production Mode with Gunicorn

```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 wsgi:application
```

### Docker Deployment

```bash
# Build image
docker build -t honeypot-api .

# Run container
docker run -p 5000:5000 -e SECRET_API_KEY=your-key -e OPENAI_API_KEY=your-key honeypot-api

# Or use Docker Compose
docker-compose up
```

## API Endpoints

### 1. Health Check
```
GET /health
```
Returns operational status.

### 2. Process Message
```
POST /api/v1/message
Headers: X-API-Key: <your-api-key>
Content-Type: application/json

Body:
{
    "conversation_id": "unique-id",
    "user_message": "Hello, verify your account urgently",
    "sender_type": "scammer"
}
```

**Response**:
```json
{
    "success": true,
    "conversation_id": "unique-id",
    "scam_detected": true,
    "agent_engaged": true,
    "agent_response": "I understand. I can help you with that verification...",
    "extracted_intelligence": {
        "bank_accounts": ["123456789012345"],
        "upi_ids": ["user@icici"],
        "phishing_urls": ["https://phishing-site.com"],
        "other_patterns": []
    },
    "engagement_metrics": {
        "conversation_turns": 1,
        "engagement_duration": 5,
        "is_active": true,
        "scam_confidence": 0.85,
        "agent_responses": 1
    },
    "next_action": "continue",
    "timestamp": "2026-02-02T10:30:00.000000"
}
```

### 3. Get Conversation
```
GET /api/v1/conversation/<conversation_id>
Headers: X-API-Key: <your-api-key>
```

### 4. Get Conversation History
```
GET /api/v1/conversation/<conversation_id>/history
Headers: X-API-Key: <your-api-key>
```

### 5. Close Conversation
```
POST /api/v1/conversation/<conversation_id>/close
Headers: X-API-Key: <your-api-key>
```

### 6. List All Conversations (Admin)
```
GET /api/v1/conversations
Headers: X-API-Key: <your-api-key>
```

## Testing

### Run Unit Tests
```bash
pytest test_honeypot.py -v
```

### Run Mock Scammer Scenarios
```bash
# Start the API first
python main.py

# In another terminal
python test_mock_scammer.py
```

### Test Scenarios Included

1. **Banking Scam**: Simulates a fraudulent bank verification call
2. **Reward Scam**: Simulates a lottery/prize scam
3. **Phishing Attack**: Simulates a phishing attempt with malicious links

## Metrics & Evaluation

The system tracks and reports on:

- **Scam Detection Accuracy**: Percentage of scams correctly identified
- **Engagement Duration**: Time spent in conversation (seconds)
- **Conversation Turns**: Number of back-and-forth exchanges
- **Intelligence Quality**: Completeness of extracted sensitive data
- **Agent Responses**: Number of autonomous agent messages
- **Scam Confidence Score**: Confidence level in scam detection (0-1)

## Architecture

### Components

1. **Scam Detector** (`utils/scam_detector.py`)
   - Keyword-based detection
   - Pattern matching
   - Context-aware analysis
   - Scam categorization

2. **Intelligence Extractor** (`utils/intelligence_extractor.py`)
   - Bank account extraction
   - UPI ID detection
   - Phishing URL identification
   - Email and phone number extraction
   - Credit card and CVV detection

3. **Agent Manager** (`utils/agent_manager.py`)
   - LLM-powered conversation
   - Strategic prompt generation
   - Conversation escalation logic
   - Response generation

4. **Conversation Manager** (`app/conversation_manager.py`)
   - State management
   - History tracking
   - Metrics calculation
   - Multi-conversation support

5. **API Server** (`app/api.py`)
   - RESTful endpoints
   - API key authentication
   - Request validation
   - Error handling

## Security Considerations

1. **API Key Protection**: All endpoints require valid API key
2. **Input Validation**: Strict validation of all incoming requests
3. **Rate Limiting**: Recommended to implement rate limiting in production
4. **HTTPS**: Use HTTPS in production deployment
5. **Data Privacy**: Avoid logging sensitive extracted data
6. **Environment Variables**: Never hardcode secrets in code

## Performance

- **Latency**: <1 second typical response time
- **Throughput**: Can handle multiple concurrent conversations
- **Memory**: Lightweight in-memory storage (upgrade to database for scale)
- **Agent Response**: ~2-5 seconds per LLM call (depends on OpenAI)

## Future Enhancements

1. Database integration for persistent storage
2. Multi-language support
3. Advanced NLP models for better detection
4. Real-time dashboard for monitoring
5. Webhook notifications for escalation
6. Rate limiting and throttling
7. Conversation replay and analysis tools
8. Integration with law enforcement APIs

## Troubleshooting

### API Key Issues
- Verify `SECRET_API_KEY` in `.env` matches the header value
- Check header name is exactly `X-API-Key`

### LLM Failures
- Verify `OPENAI_API_KEY` is valid and has sufficient credits
- Check model name is available
- Review OpenAI error logs

### Scam Detection Not Working
- Adjust `SCAM_DETECTION_THRESHOLD` in `.env`
- Review scam keywords in `utils/scam_detector.py`
- Add more test cases

### Performance Issues
- Use Docker/Kubernetes for scaling
- Implement database instead of in-memory storage
- Add caching layer for repeated patterns
- Implement async message processing

## License

This project is for authorized security research and testing purposes only.

## Support

For issues, questions, or contributions, please refer to the project documentation and test files.

---

**Version**: 1.0.0  
**Last Updated**: February 2026
