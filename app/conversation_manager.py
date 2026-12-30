from typing import Dict, List, Optional
from datetime import datetime
import json
from models.schemas import (
    ConversationState,
    ConversationHistoryItem,
    ExtractedIntelligence,
    EngagementMetrics
)
from utils.intelligence_extractor import IntelligenceExtractor
from utils.scam_detector import detect_scam_intent, analyze_message_context

class ConversationManager:
    """Manages conversation state, history, and intelligence extraction."""
    
    # In-memory storage (replace with database in production)
    _conversations: Dict[str, ConversationState] = {}
    
    @classmethod
    def create_conversation(cls, conversation_id: str) -> ConversationState:
        """Create a new conversation."""
        now = datetime.utcnow().isoformat()
        
        state = ConversationState(
            conversation_id=conversation_id,
            history=[],
            scam_detected=False,
            agent_engaged=False,
            extracted_intel=ExtractedIntelligence(),
            metrics=EngagementMetrics(),
            created_at=now,
            last_activity=now
        )
        
        cls._conversations[conversation_id] = state
        return state
    
    @classmethod
    def get_conversation(cls, conversation_id: str) -> Optional[ConversationState]:
        """Retrieve conversation state."""
        return cls._conversations.get(conversation_id)
    
    @classmethod
    def add_message(cls, 
                   conversation_id: str,
                   role: str,
                   content: str) -> bool:
        """Add a message to conversation history."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return False
        
        item = ConversationHistoryItem(
            role=role,
            content=content,
            timestamp=datetime.utcnow().isoformat()
        )
        
        state.history.append(item)
        state.last_activity = datetime.utcnow().isoformat()
        
        return True
    
    @classmethod
    def update_scam_detection(cls,
                             conversation_id: str,
                             detected: bool,
                             confidence: float) -> bool:
        """Update scam detection status."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return False
        
        state.scam_detected = detected
        state.metrics.scam_confidence = confidence
        
        return True
    
    @classmethod
    def mark_agent_engaged(cls, conversation_id: str) -> bool:
        """Mark when autonomous agent is engaged."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return False
        
        state.agent_engaged = True
        return True
    
    @classmethod
    def update_metrics(cls,
                      conversation_id: str,
                      turns: int = None,
                      agent_responses: int = None) -> bool:
        """Update engagement metrics."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return False
        
        if turns is not None:
            state.metrics.conversation_turns = turns
        
        if agent_responses is not None:
            state.metrics.agent_responses = agent_responses
        
        # Calculate duration
        if state.created_at:
            created = datetime.fromisoformat(state.created_at)
            last = datetime.fromisoformat(state.last_activity)
            duration = (last - created).total_seconds()
            state.metrics.engagement_duration = int(duration)
        
        return True
    
    @classmethod
    def extract_and_update_intelligence(cls, conversation_id: str) -> ExtractedIntelligence:
        """Extract intelligence from entire conversation."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return ExtractedIntelligence()
        
        # Combine all messages for analysis
        full_text = " ".join([item.content for item in state.history])
        
        # Extract using IntelligenceExtractor
        extractor = IntelligenceExtractor()
        all_intel = extractor.extract_all_intelligence(full_text)
        
        # Create ExtractedIntelligence object
        extracted = ExtractedIntelligence(
            bank_accounts=all_intel.get('bank_accounts', []),
            upi_ids=all_intel.get('upi_ids', []),
            phishing_urls=all_intel.get('phishing_urls', []),
            other_patterns=[
                *all_intel.get('email_addresses', []),
                *all_intel.get('phone_numbers', [])
            ],
            raw_intel=full_text[:500]  # Store first 500 chars
        )
        
        state.extracted_intel = extracted
        return extracted
    
    @classmethod
    def get_conversation_history_for_api(cls, 
                                         conversation_id: str) -> List[Dict]:
        """Get conversation history in API format."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return []
        
        history = []
        for item in state.history:
            history.append({
                "role": item.role,
                "content": item.content,
                "timestamp": item.timestamp
            })
        
        return history
    
    @classmethod
    def should_continue_conversation(cls, conversation_id: str) -> bool:
        """Determine if conversation should continue."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return False
        
        # Don't continue if max turns reached
        MAX_TURNS = 50
        if state.metrics.conversation_turns >= MAX_TURNS:
            return False
        
        # Continue if not marked as inactive
        return state.metrics.is_active
    
    @classmethod
    def end_conversation(cls, conversation_id: str) -> bool:
        """End an active conversation."""
        state = cls.get_conversation(conversation_id)
        if not state:
            return False
        
        state.metrics.is_active = False
        return True
    
    @classmethod
    def get_all_conversations(cls) -> Dict[str, ConversationState]:
        """Get all conversations (for monitoring/admin)."""
        return cls._conversations.copy()
