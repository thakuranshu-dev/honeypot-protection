from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

class MessageInput(BaseModel):
    conversation_id: str
    user_message: str
    sender_type: str = "scammer"  # "scammer" or "system"
    timestamp: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None

class ConversationHistoryItem(BaseModel):
    role: str  # "user", "assistant", "system"
    content: str
    timestamp: Optional[str] = None

class ExtractedIntelligence(BaseModel):
    bank_accounts: List[str] = []
    upi_ids: List[str] = []
    phishing_urls: List[str] = []
    other_patterns: List[str] = []
    raw_intel: Optional[str] = None

class EngagementMetrics(BaseModel):
    conversation_turns: int = 0
    engagement_duration: int = 0  # in seconds
    is_active: bool = True
    scam_confidence: float = 0.0
    agent_responses: int = 0

class APIResponse(BaseModel):
    success: bool
    conversation_id: str
    scam_detected: bool
    agent_engaged: bool
    agent_response: Optional[str] = None
    extracted_intelligence: ExtractedIntelligence
    engagement_metrics: EngagementMetrics
    next_action: str = "continue"  # "continue", "escalate", "terminate"
    timestamp: str
    errors: List[str] = []

class ConversationState(BaseModel):
    conversation_id: str
    history: List[ConversationHistoryItem] = []
    scam_detected: bool = False
    agent_engaged: bool = False
    extracted_intel: ExtractedIntelligence = ExtractedIntelligence()
    metrics: EngagementMetrics = EngagementMetrics()
    created_at: str
    last_activity: str
