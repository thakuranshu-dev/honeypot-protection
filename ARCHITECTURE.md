"""
HoneyPot Agentic System - Architecture & Design Document
"""

ARCHITECTURE = """
# HoneyPot Agentic System - Architecture Document

## System Overview

The HoneyPot Agentic System is an AI-powered intelligence extraction platform designed to:
1. Detect scam messages in real-time
2. Engage scammers autonomously via AI agents
3. Extract sensitive intelligence (bank accounts, UPI IDs, phishing URLs)
4. Maintain believable multi-turn conversations
5. Provide detailed metrics and analysis

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Message Input (Scammer)                  │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                   Flask API Server (Port 5000)              │
│  - Request validation                                       │
│  - Authentication (API Key)                                 │
│  - Request routing                                          │
└────────────────────────────┬────────────────────────────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
┌──────────────────┐ ┌──────────────────┐ ┌──────────────────┐
│  Scam Detector   │ │Conversation      │ │ Agent Manager    │
│                  │ │ Manager          │ │                  │
│ - Keyword match  │ │                  │ │ - LLM calls      │
│ - Pattern match  │ │ - State tracking │ │ - Prompt gen     │
│ - Context check  │ │ - History store  │ │ - Strategy       │
│ - Score calcs    │ │ - Metrics calc   │ │ - Escalation     │
└─────────┬────────┘ └────────┬─────────┘ └────────┬─────────┘
          │                   │                    │
          └───────────────────┼────────────────────┘
                              │
                              ▼
                ┌─────────────────────────────────┐
                │ Intelligence Extractor          │
                │                                 │
                │ - Bank account detection        │
                │ - UPI ID extraction             │
                │ - Phishing URL detection        │
                │ - Email/phone extraction        │
                │ - Credit card detection         │
                └────────────┬────────────────────┘
                             │
                             ▼
                    ┌────────────────────┐
                    │  Conversation      │
                    │  Memory (In-Memory)│
                    │  or Database       │
                    └────────────────────┘
                             │
                             ▼
                  ┌─────────────────────┐
                  │ JSON Response       │
                  │ - Scam status       │
                  │ - Agent response    │
                  │ - Metrics          │
                  │ - Intelligence     │
                  └─────────────────────┘
```

## Component Architecture

### 1. API Layer (app/api.py)
**Responsibilities:**
- Handle HTTP requests/responses
- Validate API keys
- Route requests to appropriate handlers
- Return formatted JSON responses
- Error handling and logging

**Key Endpoints:**
- POST /api/v1/message - Process message
- GET /api/v1/conversation/<id> - Get details
- GET /api/v1/conversation/<id>/history - Get history
- POST /api/v1/conversation/<id>/close - Close conversation
- GET /api/v1/conversations - List all

### 2. Scam Detection Layer (utils/scam_detector.py)
**Responsibilities:**
- Analyze incoming messages for scam indicators
- Maintain conversation context
- Assign confidence scores
- Categorize scam types

**Detection Methods:**
- Keyword matching (SCAM_KEYWORDS dictionary)
- Pattern recognition (regex patterns)
- Context analysis (conversation history)
- Confidence scoring (0.0-1.0)

**Scam Categories:**
- Banking scams
- Reward/lottery scams
- Identity theft
- Phishing attacks
- General scams

**Decision Logic:**
```
if scam_confidence >= SCAM_DETECTION_THRESHOLD:
    scam_detected = True
else:
    scam_detected = False
```

### 3. Agent Manager (utils/agent_manager.py)
**Responsibilities:**
- Generate AI responses using OpenAI API
- Maintain social engineering strategy
- Manage conversation flow
- Generate strategic prompts

**Features:**
- LLM-powered conversation
- Customized prompts per scam type
- Escalation detection
- Response generation

**Integration:**
- Uses OpenAI API (gpt-3.5-turbo by default)
- Configurable temperature and tokens
- Error handling and fallback responses

### 4. Intelligence Extractor (utils/intelligence_extractor.py)
**Responsibilities:**
- Extract sensitive information from conversations
- Pattern-based detection
- Multiple intelligence types

**Extracted Data Types:**
1. **Bank Accounts**: 9-18 digit sequences
2. **UPI IDs**: user@bank format
3. **Phishing URLs**: HTTP/HTTPS links and shortened URLs
4. **Email Addresses**: Standard email format
5. **Phone Numbers**: Multiple formats (international, US, 10-digit)
6. **Credit Cards**: 16-digit patterns
7. **CVV/Security Codes**: 3-4 digit sequences
8. **Dates**: MM/YY and MM/YYYY formats

### 5. Conversation Manager (app/conversation_manager.py)
**Responsibilities:**
- Maintain conversation state
- Store conversation history
- Track metrics
- Manage intelligence updates

**Data Structures:**
- ConversationState: Complete conversation record
- ConversationHistoryItem: Individual message
- ExtractedIntelligence: Extracted data
- EngagementMetrics: Performance metrics

**State Management:**
```python
class ConversationState:
    - conversation_id: str
    - history: List[ConversationHistoryItem]
    - scam_detected: bool
    - agent_engaged: bool
    - extracted_intel: ExtractedIntelligence
    - metrics: EngagementMetrics
    - created_at: datetime
    - last_activity: datetime
```

## Data Flow

### 1. Incoming Message Processing
```
1. Receive message via /api/v1/message
2. Validate API key
3. Parse JSON input
4. Create/retrieve conversation state
5. Add message to history
6. Process through scam detector
7. Check for agent engagement
8. Return response
```

### 2. Scam Detection Flow
```
1. Analyze current message for keywords
2. Check conversation history context
3. Apply pattern matching
4. Calculate confidence score
5. Determine if scam_detected (confidence >= threshold)
6. Categorize scam type if detected
7. Return (bool, float) tuple
```

### 3. Agent Engagement Flow
```
1. Check if scam_detected
2. Check if agent_engaged status
3. If both true, generate agent response:
   a. Get conversation history
   b. Prepare messages for LLM
   c. Call OpenAI API
   d. Parse response
   e. Add to conversation history
4. Return agent_response
```

### 4. Intelligence Extraction Flow
```
1. Combine all conversation messages
2. Run through each extractor:
   a. extract_bank_accounts()
   b. extract_upi_ids()
   c. extract_phishing_urls()
   d. extract_email_addresses()
   e. extract_phone_numbers()
   f. extract_account_details()
3. Combine results
4. Update conversation state
5. Return ExtractedIntelligence object
```

## Data Models

### MessageInput (Request)
```json
{
    "conversation_id": "string",
    "user_message": "string",
    "sender_type": "string (optional)",
    "timestamp": "string (optional)",
    "metadata": "object (optional)"
}
```

### APIResponse (Response)
```json
{
    "success": boolean,
    "conversation_id": "string",
    "scam_detected": boolean,
    "agent_engaged": boolean,
    "agent_response": "string|null",
    "extracted_intelligence": {
        "bank_accounts": ["string"],
        "upi_ids": ["string"],
        "phishing_urls": ["string"],
        "other_patterns": ["string"]
    },
    "engagement_metrics": {
        "conversation_turns": integer,
        "engagement_duration": integer,
        "is_active": boolean,
        "scam_confidence": float,
        "agent_responses": integer
    },
    "next_action": "string",
    "timestamp": "string",
    "errors": ["string"]
}
```

## Configuration

### Environment Variables (settings.py)
```python
# API Configuration
API_PORT = 5000
API_HOST = '0.0.0.0'
DEBUG_MODE = False
SECRET_API_KEY = 'your-secret-key'

# LLM Configuration
OPENAI_API_KEY = 'your-openai-key'
MODEL_NAME = 'gpt-3.5-turbo'
MAX_TOKENS = 500
TEMPERATURE = 0.7

# Scam Detection
SCAM_DETECTION_THRESHOLD = 0.7

# Conversation Settings
MAX_CONVERSATION_TURNS = 50
CONVERSATION_TIMEOUT = 3600

# Logging
LOG_LEVEL = 'INFO'
LOG_FILE = 'honeypot.log'
```

## Scalability Considerations

### Current State (Single Server)
- In-memory conversation storage
- Sequential request processing
- Single LLM API connection

### Scaling to Medium (100+ conversations/hour)
- Move to database (PostgreSQL/MongoDB)
- Add Redis caching
- Load balancer for multiple servers
- Connection pooling for LLM API

### Scaling to Large (1000+ conversations/hour)
- Kubernetes orchestration
- Distributed conversation store
- Message queue (RabbitMQ/Kafka)
- LLM batch processing
- Horizontal pod autoscaling

## Security Architecture

### Authentication
- API Key validation on every request
- Header-based API key (X-API-Key)
- Configurable key rotation

### Authorization
- Role-based access (future enhancement)
- Endpoint-level permissions
- Request rate limiting

### Data Protection
- No sensitive data logged
- Sanitized error messages
- Secure environment variables
- HTTPS in production

### Input Validation
- Pydantic models for request validation
- Message length limits
- Conversation ID validation
- API key format validation

## Performance Metrics

### Expected Performance
- Message processing: <1 second
- LLM response: 2-5 seconds
- Scam detection accuracy: 85-95%
- False positive rate: <5%
- Agent engagement quality: 80%+

### Monitoring Points
- API response times
- Error rates
- Scam detection accuracy
- Agent response quality
- Intelligence extraction completeness
- Conversation duration
- System resource usage

## Error Handling Strategy

### Error Categories
1. **Validation Errors** (400)
   - Invalid JSON
   - Missing required fields
   - Invalid data types

2. **Authentication Errors** (401)
   - Missing API key
   - Invalid API key
   - Expired token

3. **Not Found Errors** (404)
   - Conversation not found
   - Endpoint not found

4. **Server Errors** (500)
   - LLM API failures
   - Database errors
   - Unexpected exceptions

### Recovery Strategy
- Graceful degradation
- Fallback responses for LLM failures
- Retry logic for transient errors
- Comprehensive error logging

## Future Enhancements

### Phase 2
- Multi-language support
- Advanced NLP models (GPT-4)
- Webhook notifications
- Real-time dashboard

### Phase 3
- Machine learning scam detection
- Database integration
- Rate limiting
- Advanced monitoring

### Phase 4
- Distributed processing
- Federated learning
- Integration with law enforcement APIs
- Blockchain for evidence preservation

---

Version 1.0.0 - February 2026
"""

if __name__ == '__main__':
    print(ARCHITECTURE)
