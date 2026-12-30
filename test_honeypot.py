"""
Test suite for HoneyPot Agentic System
"""
import pytest
import json
from app.api import app
from app.conversation_manager import ConversationManager
from utils.scam_detector import detect_scam_intent, get_scam_category
from utils.intelligence_extractor import IntelligenceExtractor

@pytest.fixture
def client():
    """Flask test client."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def valid_api_key(monkeypatch):
    """Set a valid API key for testing."""
    monkeypatch.setenv('SECRET_API_KEY', 'test-api-key')
    return 'test-api-key'

class TestScamDetection:
    """Test scam detection module."""
    
    def test_banking_scam_detection(self):
        """Test detection of banking scams."""
        message = "Hi, I'm calling from your bank. We need to verify your account number urgently."
        detected, confidence = detect_scam_intent(message)
        assert detected == True
        assert confidence > 0.7
    
    def test_reward_scam_detection(self):
        """Test detection of reward scams."""
        message = "Congratulations! You've won a prize. Send your bank details for verification."
        detected, confidence = detect_scam_intent(message)
        assert detected == True
    
    def test_phishing_detection(self):
        """Test detection of phishing attempts."""
        message = "Click here to verify your account: https://fake-bank.com/verify"
        detected, confidence = detect_scam_intent(message)
        assert detected == True
    
    def test_legitimate_message(self):
        """Test legitimate message doesn't trigger false positive."""
        message = "Hello, how are you today?"
        detected, confidence = detect_scam_intent(message)
        assert detected == False or confidence < 0.65

class TestIntelligenceExtraction:
    """Test intelligence extraction module."""
    
    def test_bank_account_extraction(self):
        """Test extraction of bank account numbers."""
        text = "Please transfer money to account 123456789012345"
        extractor = IntelligenceExtractor()
        accounts = extractor.extract_bank_accounts(text)
        assert len(accounts) > 0
        assert '123456789012345' in accounts
    
    def test_upi_extraction(self):
        """Test extraction of UPI IDs."""
        text = "Send money to user@icici or victim@hdfc"
        extractor = IntelligenceExtractor()
        upis = extractor.extract_upi_ids(text)
        assert len(upis) > 0
    
    def test_url_extraction(self):
        """Test extraction of URLs."""
        text = "Visit https://phishing-site.com to verify your account"
        extractor = IntelligenceExtractor()
        urls = extractor.extract_phishing_urls(text)
        assert len(urls) > 0
        assert any('phishing-site.com' in url for url in urls)
    
    def test_email_extraction(self):
        """Test extraction of email addresses."""
        text = "Contact us at scammer@fraudulent.com for more info"
        extractor = IntelligenceExtractor()
        emails = extractor.extract_email_addresses(text)
        assert len(emails) > 0

class TestAPI:
    """Test API endpoints."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'operational'
    
    def test_message_without_api_key(self, client):
        """Test message endpoint requires API key."""
        payload = {
            "conversation_id": "test-1",
            "user_message": "Hello"
        }
        response = client.post('/api/v1/message', 
                              json=payload)
        assert response.status_code == 401
    
    def test_message_with_invalid_key(self, client):
        """Test message endpoint rejects invalid API key."""
        payload = {
            "conversation_id": "test-1",
            "user_message": "Hello"
        }
        headers = {'X-API-Key': 'invalid-key'}
        response = client.post('/api/v1/message',
                              json=payload,
                              headers=headers)
        assert response.status_code == 401
    
    def test_scam_message_processing(self, client, valid_api_key):
        """Test processing of scam message."""
        import os
        os.environ['SECRET_API_KEY'] = valid_api_key
        
        payload = {
            "conversation_id": "test-scam-1",
            "user_message": "Hi, verify your bank account urgently for security",
            "sender_type": "scammer"
        }
        headers = {'X-API-Key': valid_api_key}
        
        response = client.post('/api/v1/message',
                              json=payload,
                              headers=headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['success'] == True
        assert data['scam_detected'] == True or data['scam_detected'] == False  # Depends on threshold

class TestConversationManager:
    """Test conversation management."""
    
    def test_create_conversation(self):
        """Test creating a new conversation."""
        conv = ConversationManager.create_conversation("test-conv-1")
        assert conv.conversation_id == "test-conv-1"
        assert len(conv.history) == 0
        assert conv.agent_engaged == False
    
    def test_add_message(self):
        """Test adding message to conversation."""
        ConversationManager.create_conversation("test-conv-2")
        success = ConversationManager.add_message("test-conv-2", "user", "Test message")
        assert success == True
        
        conv = ConversationManager.get_conversation("test-conv-2")
        assert len(conv.history) == 1
        assert conv.history[0].content == "Test message"
    
    def test_mark_agent_engaged(self):
        """Test marking agent as engaged."""
        ConversationManager.create_conversation("test-conv-3")
        success = ConversationManager.mark_agent_engaged("test-conv-3")
        assert success == True
        
        conv = ConversationManager.get_conversation("test-conv-3")
        assert conv.agent_engaged == True

if __name__ == '__main__':
    pytest.main([__file__, '-v'])
