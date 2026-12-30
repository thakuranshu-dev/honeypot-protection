"""
Advanced scam detection with machine learning potential
"""
import json
from typing import Dict, List, Tuple
from config.settings import SCAM_DETECTION_THRESHOLD

# Expanded scam patterns and sophistication levels

ADVANCED_SCAM_PATTERNS = {
    'urgency_indicators': [
        r'\b(urgent|asap|immediately|right now|within \d+ hours?|quickly|hurry|rush)\b',
        r'\b(act now|do not delay|time-sensitive|limited time|deadline)\b'
    ],
    
    'authority_claims': [
        r'\b(bank|government|police|irs|fbi|federal|authority|official)\b',
        r'\b(verification|confirm|authenticate|validate|authorize)\b'
    ],
    
    'financial_targets': [
        r'\b(account|card|password|pin|otp|cvv|ssn|routing|swift)\b',
        r'\b(transfer|wire|payment|crypto|bitcoin|wallet)\b'
    ],
    
    'emotional_triggers': [
        r'\b(congratulations|prize|winner|inherit|refund|compensation|reward)\b',
        r'\b(problem|issue|fraud|suspicious|compromise|breach|risk)\b'
    ],
    
    'technical_links': [
        r'https?://[^\s]+',
        r'bit\.ly|short\.url|tinyurl|goo\.gl',
        r'click.{0,50}(link|here|verify)'
    ]
}

def calculate_advanced_scam_score(message: str, conversation_history: List[str] = None) -> Tuple[float, Dict]:
    """
    Calculate sophisticated scam score with multiple factors.
    
    Returns:
        Tuple of (score, analysis_details)
    """
    import re
    
    message_lower = message.lower()
    score = 0.0
    analysis = {
        'urgency_score': 0.0,
        'authority_score': 0.0,
        'financial_score': 0.0,
        'emotional_score': 0.0,
        'technical_score': 0.0,
        'patterns_matched': [],
        'risk_level': 'low'
    }
    
    # Check urgency indicators
    urgency_matches = 0
    for pattern in ADVANCED_SCAM_PATTERNS['urgency_indicators']:
        if re.search(pattern, message_lower):
            urgency_matches += 1
    analysis['urgency_score'] = min(urgency_matches * 0.15, 0.3)
    
    # Check authority claims
    authority_matches = 0
    for pattern in ADVANCED_SCAM_PATTERNS['authority_claims']:
        if re.search(pattern, message_lower):
            authority_matches += 1
    analysis['authority_score'] = min(authority_matches * 0.12, 0.25)
    
    # Check financial targets
    financial_matches = 0
    for pattern in ADVANCED_SCAM_PATTERNS['financial_targets']:
        if re.search(pattern, message_lower):
            financial_matches += 1
    analysis['financial_score'] = min(financial_matches * 0.2, 0.4)
    
    # Check emotional triggers
    emotional_matches = 0
    for pattern in ADVANCED_SCAM_PATTERNS['emotional_triggers']:
        if re.search(pattern, message_lower):
            emotional_matches += 1
    analysis['emotional_score'] = min(emotional_matches * 0.1, 0.2)
    
    # Check technical elements
    technical_matches = 0
    for pattern in ADVANCED_SCAM_PATTERNS['technical_links']:
        if re.search(pattern, message_lower):
            technical_matches += 1
    analysis['technical_score'] = min(technical_matches * 0.15, 0.25)
    
    # Calculate total score
    score = (
        analysis['urgency_score'] +
        analysis['authority_score'] +
        analysis['financial_score'] +
        analysis['emotional_score'] +
        analysis['technical_score']
    )
    
    # Apply conversation history boost
    if conversation_history:
        history_score = sum(
            calculate_advanced_scam_score(msg)[0] 
            for msg in conversation_history[-5:] if msg
        ) / len(conversation_history[-5:]) if len(conversation_history) > 0 else 0
        
        score = (score * 0.7) + (history_score * 0.3)
    
    # Normalize to 0-1
    score = min(score, 1.0)
    
    # Determine risk level
    if score >= 0.8:
        analysis['risk_level'] = 'critical'
    elif score >= 0.6:
        analysis['risk_level'] = 'high'
    elif score >= 0.4:
        analysis['risk_level'] = 'medium'
    else:
        analysis['risk_level'] = 'low'
    
    return score, analysis

def identify_scam_type(message: str) -> Dict[str, float]:
    """Identify the specific type of scam with confidence scores."""
    import re
    
    message_lower = message.lower()
    scam_types = {
        'banking_scam': 0.0,
        'investment_fraud': 0.0,
        'romance_scam': 0.0,
        'tech_support_scam': 0.0,
        'tax_scam': 0.0,
        'phishing': 0.0,
        'fake_lottery': 0.0,
        'impersonation': 0.0
    }
    
    # Banking scam indicators
    banking_patterns = r'(bank|account|routing|swift|transfer|wire|atm|debit|credit)'
    if re.search(banking_patterns, message_lower):
        scam_types['banking_scam'] += 0.5
    if re.search(r'(verify|confirm|update).{0,30}(account|information)', message_lower):
        scam_types['banking_scam'] += 0.3
    
    # Investment fraud
    investment_patterns = r'(invest|stock|crypto|bitcoin|forex|guarantee|profit|return)'
    if re.search(investment_patterns, message_lower):
        scam_types['investment_fraud'] += 0.5
    
    # Romance scam
    romance_patterns = r'(love|relationship|meet|dating|marry|lonely|beautiful)'
    if re.search(romance_patterns, message_lower):
        scam_types['romance_scam'] += 0.4
    
    # Tech support scam
    tech_patterns = r'(windows|microsoft|apple|virus|malware|infected|technical|support)'
    if re.search(tech_patterns, message_lower):
        scam_types['tech_support_scam'] += 0.5
    
    # Tax/IRS scam
    tax_patterns = r'(tax|irs|refund|audit|penalty|fine|payment due)'
    if re.search(tax_patterns, message_lower):
        scam_types['tax_scam'] += 0.5
    
    # Phishing
    phishing_patterns = r'(click|link|verify|confirm|authenticate|password|credential)'
    if re.search(phishing_patterns, message_lower) and re.search(r'https?://', message_lower):
        scam_types['phishing'] += 0.5
    
    # Fake lottery
    lottery_patterns = r'(lottery|prize|winner|congratulations|claim|winnings|jackpot)'
    if re.search(lottery_patterns, message_lower):
        scam_types['fake_lottery'] += 0.5
    
    # Impersonation
    impersonation_patterns = r'(representative|agent|officer|official|authority|department)'
    if re.search(impersonation_patterns, message_lower):
        scam_types['impersonation'] += 0.3
    
    # Normalize scores to 0-1
    total = sum(scam_types.values())
    if total > 0:
        for key in scam_types:
            scam_types[key] = min(scam_types[key] / total, 1.0)
    
    return scam_types
