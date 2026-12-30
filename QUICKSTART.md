QUICK START GUIDE - HoneyPot Agentic System
============================================

## Setup (5 minutes)

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure environment:
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   ```

3. Run the API:
   ```bash
   python main.py
   ```

The API will start on http://localhost:5000

## Testing the System

In a new terminal, run:

```bash
python quickstart.py demo
```

This will:
- Send sample scam messages
- Show real-time detection and agent responses
- Display extracted intelligence
- Show engagement metrics

## API Usage Example

```python
import requests

# Prepare message
payload = {
    "conversation_id": "conv-123",
    "user_message": "Hi, verify your bank account urgently",
    "sender_type": "scammer"
}

# Send to API
response = requests.post(
    "http://localhost:5000/api/v1/message",
    json=payload,
    headers={"X-API-Key": "your-secret-api-key-change-me"}
)

# Get response
result = response.json()
print(f"Scam Detected: {result['scam_detected']}")
print(f"Agent Response: {result.get('agent_response')}")
print(f"Intelligence: {result['extracted_intelligence']}")
```

## Endpoints

- POST /api/v1/message - Process scam message
- GET /api/v1/conversation/<id> - Get conversation details
- GET /api/v1/conversation/<id>/history - Get full history
- POST /api/v1/conversation/<id>/close - Close conversation
- GET /api/v1/conversations - List all (admin)
- GET /health - Health check

## Key Features

✓ Scam detection with confidence scoring
✓ Autonomous AI agent for engagement
✓ Bank account and UPI ID extraction
✓ Phishing URL detection
✓ Multi-turn conversation support
✓ Engagement metrics and analytics
✓ API key authentication
✓ Production-ready with Docker support

## Configuration

Edit .env to customize:

- SCAM_DETECTION_THRESHOLD: Detection sensitivity (0.0-1.0)
- MAX_CONVERSATION_TURNS: Conversation limit
- TEMPERATURE: Agent creativity (0.0-1.0)
- MODEL_NAME: LLM model to use

## Troubleshooting

**API won't start?**
- Check if port 5000 is in use: `lsof -i :5000`
- Verify Python 3.8+: `python --version`
- Check .env file exists

**Scams not detecting?**
- Lower SCAM_DETECTION_THRESHOLD in .env
- Check scam keywords in utils/scam_detector.py

**Agent not responding?**
- Verify OPENAI_API_KEY in .env is valid
- Check OpenAI API credits

## Next Steps

1. Review README.md for detailed documentation
2. Run unit tests: `pytest test_honeypot.py`
3. Deploy with Docker: `docker-compose up`
4. Customize agent prompts in utils/agent_manager.py
5. Integrate with your systems via API

## Support

- Documentation: README.md
- Tests: test_honeypot.py, test_mock_scammer.py
- Examples: quickstart.py, test_mock_scammer.py
- Issues: Check logs in honeypot.log

---

Version 1.0.0 - Ready for Production
