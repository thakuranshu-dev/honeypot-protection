"""
Complete API Reference for HoneyPot Agentic System
"""

API_DOCUMENTATION = """
# HoneyPot Agentic System - Complete API Reference

## Base URL
http://localhost:5000 (development)
https://your-domain.com (production)

## Authentication
All API endpoints (except /health) require:
- Header: X-API-Key: <your-secret-api-key>

## Response Format
All responses return JSON with the following structure:

Success Response:
{
    "success": true,
    "timestamp": "2026-02-02T10:30:00.000000",
    ...
}

Error Response:
{
    "success": false,
    "error": "Error message",
    "timestamp": "2026-02-02T10:30:00.000000"
}

## Endpoints

### 1. Health Check
GET /health

No authentication required.

Response:
{
    "status": "operational",
    "timestamp": "2026-02-02T10:30:00.000000",
    "service": "HoneyPot Agentic System"
}

Status Codes: 200


### 2. Process Message (Main Endpoint)
POST /api/v1/message

Process incoming scam message and get AI response.

Request Body:
{
    "conversation_id": "string (required, unique identifier)",
    "user_message": "string (required, the message text)",
    "sender_type": "string (optional, default: 'scammer')",
    "timestamp": "string (optional, ISO format)",
    "metadata": {
        "key": "value"  (optional, custom metadata)
    }
}

Response:
{
    "success": true,
    "conversation_id": "string",
    "scam_detected": boolean,
    "agent_engaged": boolean,
    "agent_response": "string or null",
    "extracted_intelligence": {
        "bank_accounts": ["string"],
        "upi_ids": ["string"],
        "phishing_urls": ["string"],
        "other_patterns": ["string"]
    },
    "engagement_metrics": {
        "conversation_turns": integer,
        "engagement_duration": integer,  # seconds
        "is_active": boolean,
        "scam_confidence": float,  # 0.0-1.0
        "agent_responses": integer
    },
    "next_action": "continue|escalate|terminate",
    "timestamp": "string",
    "errors": ["string"]
}

Status Codes:
- 200: Success
- 400: Invalid request
- 401: Unauthorized (invalid/missing API key)
- 500: Server error

Example:
curl -X POST http://localhost:5000/api/v1/message \\
  -H "X-API-Key: your-secret-key" \\
  -H "Content-Type: application/json" \\
  -d '{
    "conversation_id": "conv-123",
    "user_message": "Hi, verify your bank account urgently"
  }'


### 3. Get Conversation Details
GET /api/v1/conversation/<conversation_id>

Retrieve details about a specific conversation.

Path Parameters:
- conversation_id: string (required)

Response:
{
    "conversation_id": "string",
    "scam_detected": boolean,
    "agent_engaged": boolean,
    "metrics": {
        "conversation_turns": integer,
        "engagement_duration": integer,
        "is_active": boolean,
        "scam_confidence": float,
        "agent_responses": integer
    },
    "history_length": integer,
    "extracted_intelligence": {
        "bank_accounts": ["string"],
        "upi_ids": ["string"],
        "phishing_urls": ["string"],
        "other_patterns": ["string"]
    },
    "created_at": "string (ISO format)",
    "last_activity": "string (ISO format)"
}

Status Codes:
- 200: Success
- 401: Unauthorized
- 404: Conversation not found
- 500: Server error

Example:
curl -X GET http://localhost:5000/api/v1/conversation/conv-123 \\
  -H "X-API-Key: your-secret-key"


### 4. Get Conversation History
GET /api/v1/conversation/<conversation_id>/history

Retrieve full message history for a conversation.

Path Parameters:
- conversation_id: string (required)

Response:
{
    "conversation_id": "string",
    "history": [
        {
            "role": "user|assistant|system",
            "content": "string",
            "timestamp": "string"
        }
    ],
    "total_messages": integer
}

Status Codes:
- 200: Success
- 401: Unauthorized
- 404: Conversation not found
- 500: Server error

Example:
curl -X GET http://localhost:5000/api/v1/conversation/conv-123/history \\
  -H "X-API-Key: your-secret-key"


### 5. Close Conversation
POST /api/v1/conversation/<conversation_id>/close

Terminate an active conversation and finalize metrics.

Path Parameters:
- conversation_id: string (required)

Response:
{
    "success": true,
    "conversation_id": "string",
    "status": "closed",
    "final_metrics": {
        "conversation_turns": integer,
        "engagement_duration": integer,
        "is_active": false,
        "scam_confidence": float,
        "agent_responses": integer
    },
    "final_intelligence": {
        "bank_accounts": ["string"],
        "upi_ids": ["string"],
        "phishing_urls": ["string"],
        "other_patterns": ["string"]
    }
}

Status Codes:
- 200: Success
- 401: Unauthorized
- 404: Conversation not found
- 500: Server error

Example:
curl -X POST http://localhost:5000/api/v1/conversation/conv-123/close \\
  -H "X-API-Key: your-secret-key"


### 6. List All Conversations (Admin)
GET /api/v1/conversations

List all conversations (use with caution in production).

Response:
{
    "total_conversations": integer,
    "conversations": [
        {
            "conversation_id": "string",
            "scam_detected": boolean,
            "agent_engaged": boolean,
            "turns": integer,
            "is_active": boolean,
            "created_at": "string"
        }
    ]
}

Status Codes:
- 200: Success
- 401: Unauthorized
- 500: Server error

Example:
curl -X GET http://localhost:5000/api/v1/conversations \\
  -H "X-API-Key: your-secret-key"


## Error Codes & Messages

400 Bad Request
- "Invalid JSON"
- "Invalid input: [field details]"
- "Missing required field: [field name]"

401 Unauthorized
- "Unauthorized - Invalid API key"

404 Not Found
- "Conversation not found"
- "Endpoint not found"

500 Internal Server Error
- "Internal error: [error details]"
- "Internal server error"


## Data Models

### ExtractedIntelligence
{
    "bank_accounts": ["123456789012345"],
    "upi_ids": ["user@icici", "victim@hdfc"],
    "phishing_urls": ["https://phishing-site.com"],
    "other_patterns": ["user@example.com", "1234567890"]
}

### EngagementMetrics
{
    "conversation_turns": 5,
    "engagement_duration": 120,  # seconds
    "is_active": true,
    "scam_confidence": 0.85,  # 0.0-1.0
    "agent_responses": 3
}


## Rate Limiting & Performance

- Recommended: Max 100 requests/minute per API key
- Timeout: 30 seconds per request
- Concurrent conversations: Unlimited
- Message processing: <1 second (excluding LLM calls)
- LLM response time: 2-5 seconds


## Integration Examples

### Python
```python
import requests

class HoneyPotAPI:
    def __init__(self, url, api_key):
        self.url = url
        self.headers = {"X-API-Key": api_key}
    
    def send_message(self, conv_id, message):
        response = requests.post(
            f"{self.url}/api/v1/message",
            json={"conversation_id": conv_id, "user_message": message},
            headers=self.headers
        )
        return response.json()

api = HoneyPotAPI("http://localhost:5000", "your-key")
result = api.send_message("conv-1", "Verify your account")
print(result['agent_response'])
```

### JavaScript
```javascript
async function sendMessage(conversationId, message) {
    const response = await fetch('http://localhost:5000/api/v1/message', {
        method: 'POST',
        headers: {
            'X-API-Key': 'your-key',
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            conversation_id: conversationId,
            user_message: message
        })
    });
    return await response.json();
}

const result = await sendMessage('conv-1', 'Verify your account');
console.log(result.agent_response);
```

### cURL
```bash
curl -X POST http://localhost:5000/api/v1/message \\
  -H "X-API-Key: your-secret-key" \\
  -H "Content-Type: application/json" \\
  -d '{
    "conversation_id": "conv-123",
    "user_message": "Hi, verify your bank account urgently"
  }' | jq '.'
```


## Webhook Events (Optional Future Enhancement)

When events occur, POST to configured webhook:

```json
{
    "event": "scam_detected|agent_engaged|intelligence_extracted",
    "conversation_id": "string",
    "timestamp": "string",
    "data": {}
}
```


## Best Practices

1. **API Key Management**
   - Use strong, unique keys
   - Rotate keys regularly
   - Store in secure environment variables
   - Never commit keys to version control

2. **Conversation IDs**
   - Use UUIDs or unique identifiers
   - Prefix with context (e.g., "banking-scam-123")
   - Store mapping for reference

3. **Error Handling**
   - Implement retry logic for failed requests
   - Log all API responses
   - Monitor error rates

4. **Performance**
   - Batch process multiple conversations
   - Cache conversation data
   - Use async requests where possible

5. **Security**
   - Always use HTTPS in production
   - Validate all inputs
   - Sanitize logs to remove sensitive data
   - Use VPN/private networks for internal calls


## Status Codes Summary

- 200 OK: Successful request
- 400 Bad Request: Invalid input
- 401 Unauthorized: Auth failure
- 404 Not Found: Resource not found
- 500 Internal Server Error: Server-side error


## Version History

### v1.0.0 (February 2026)
- Initial release
- Scam detection and agent engagement
- Intelligence extraction
- Multi-turn conversation support
- RESTful API with authentication
- Docker deployment support

---

For more information, see README.md and QUICKSTART.md
"""

if __name__ == '__main__':
    print(API_DOCUMENTATION)
