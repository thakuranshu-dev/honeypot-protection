import re
from typing import Tuple
from config.settings import SCAM_DETECTION_THRESHOLD

# Keywords that indicate scam intent
SCAM_KEYWORDS = {
    'banking': ['bank account', 'account number', 'routing number', 'swift', 'ifsc'],
    'payment': ['payment', 'transfer', 'send money', 'wire transfer', 'crypto'],
    'urgency': ['urgent', 'quickly', 'asap', 'immediately', 'hurry', 'right now'],
    'identity': ['verify', 'confirm identity', 'validate', 'update information'],
    'reward': ['prize', 'lottery', 'inheritance', 'reward', 'compensation', 'refund'],
    'threat': ['freeze', 'suspend', 'close', 'lock', 'dangerous', 'risk'],
    'personal': ['ssn', 'social security', 'password', 'pin', 'otp', 'private key'],
    'phishing': ['click here', 'verify link', 'update profile', 'confirm account']
}

def detect_scam_intent(message: str) -> Tuple[bool, float]:
    """
    Detect scam intent in a message using keyword matching and pattern recognition.
    
    Args:
        message: The message to analyze
        
    Returns:
        Tuple of (scam_detected, confidence_score)
    """
    message_lower = message.lower()
    scam_score = 0.0
    keyword_matches = 0
    total_categories = len(SCAM_KEYWORDS)
    
    # Check for scam keywords
    for category, keywords in SCAM_KEYWORDS.items():
        for keyword in keywords:
            if keyword in message_lower:
                scam_score += 0.15
                keyword_matches += 1
    
    # Check for urgent patterns
    if re.search(r'\b(urgent|immediate|asap|quick|hurry)\b', message_lower):
        scam_score += 0.1
    
    # Check for financial keywords with urgency
    if re.search(r'(bank|account|transfer|payment|money).{0,50}(urgent|asap|immediately)', message_lower):
        scam_score += 0.15
    
    # Check for verification requests
    if re.search(r'(verify|confirm|validate|update).{0,30}(account|identity|information|details)', message_lower):
        scam_score += 0.12
    
    # Check for suspicious links or attachments
    if re.search(r'(click|link|download|attachment)', message_lower):
        scam_score += 0.1
    
    # Normalize score
    scam_score = min(scam_score, 1.0)
    
    # Determine if scam is detected
    scam_detected = scam_score >= SCAM_DETECTION_THRESHOLD
    
    return scam_detected, scam_score

def analyze_message_context(message: str, conversation_history: list) -> Tuple[bool, float]:
    """
    Analyze message context with conversation history for better detection.
    
    Args:
        message: Current message
        conversation_history: Previous messages in the conversation
        
    Returns:
        Tuple of (scam_detected, confidence_score)
    """
    scam_detected, initial_score = detect_scam_intent(message)
    
    # Boost score if previous messages also had scam indicators
    if conversation_history:
        for prev_msg in conversation_history[-5:]:  # Check last 5 messages
            if isinstance(prev_msg, dict):
                prev_content = prev_msg.get('content', '')
            else:
                prev_content = str(prev_msg)
            
            prev_detected, prev_score = detect_scam_intent(prev_content)
            if prev_detected:
                initial_score = min(initial_score + 0.1, 1.0)
    
    # Final decision
    final_detected = initial_score >= SCAM_DETECTION_THRESHOLD
    
    return final_detected, initial_score

def get_scam_category(message: str) -> str:
    """Determine the category of scam."""
    message_lower = message.lower()
    
    if any(keyword in message_lower for keyword in SCAM_KEYWORDS['banking']):
        return "banking_scam"
    elif any(keyword in message_lower for keyword in SCAM_KEYWORDS['reward']):
        return "reward_scam"
    elif any(keyword in message_lower for keyword in SCAM_KEYWORDS['identity']):
        return "identity_theft"
    elif any(keyword in message_lower for keyword in SCAM_KEYWORDS['phishing']):
        return "phishing"
    else:
        return "general_scam"
