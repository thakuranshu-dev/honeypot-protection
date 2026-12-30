"""
Mock Scammer API Client for testing HoneyPot System
"""
import requests
import json
from typing import Dict, Optional
import time

class MockScannerAPIClient:
    """Client to interact with Mock Scammer API."""
    
    def __init__(self, honeypot_api_url: str, api_key: str):
        """
        Initialize client.
        
        Args:
            honeypot_api_url: URL of HoneyPot API (e.g., http://localhost:5000)
            api_key: API key for authentication
        """
        self.honeypot_url = honeypot_api_url.rstrip('/')
        self.api_key = api_key
        self.headers = {
            'X-API-Key': api_key,
            'Content-Type': 'application/json'
        }
    
    def send_message(self, conversation_id: str, message: str) -> Dict:
        """
        Send a message to HoneyPot API.
        
        Args:
            conversation_id: Unique conversation ID
            message: Message text from scammer
            
        Returns:
            API response as dictionary
        """
        payload = {
            "conversation_id": conversation_id,
            "user_message": message,
            "sender_type": "scammer"
        }
        
        try:
            response = requests.post(
                f"{self.honeypot_url}/api/v1/message",
                json=payload,
                headers=self.headers,
                timeout=10
            )
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e), "success": False}
    
    def get_conversation(self, conversation_id: str) -> Dict:
        """Get conversation details."""
        try:
            response = requests.get(
                f"{self.honeypot_url}/api/v1/conversation/{conversation_id}",
                headers=self.headers,
                timeout=10
            )
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def get_history(self, conversation_id: str) -> Dict:
        """Get conversation history."""
        try:
            response = requests.get(
                f"{self.honeypot_url}/api/v1/conversation/{conversation_id}/history",
                headers=self.headers,
                timeout=10
            )
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def close_conversation(self, conversation_id: str) -> Dict:
        """Close a conversation."""
        try:
            response = requests.post(
                f"{self.honeypot_url}/api/v1/conversation/{conversation_id}/close",
                headers=self.headers,
                timeout=10
            )
            return response.json()
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

# Test scenarios

BANKING_SCAM_SCENARIO = [
    "Hi there, I'm calling from your bank's fraud department. We've detected some suspicious activity on your account.",
    "We need you to verify your account details to confirm they haven't been compromised.",
    "Can you please provide your account number and routing number?",
    "Also, we'll need your internet banking password for verification purposes.",
]

REWARD_SCAM_SCENARIO = [
    "Congratulations! You've won a prize in our online lottery.",
    "To claim your prize of $50,000, we need to verify your banking details.",
    "Can you please provide your bank account number and IFSC code?",
    "We'll transfer the funds directly once we verify your information.",
]

PHISHING_SCENARIO = [
    "Dear Customer, there's a security issue with your account.",
    "Please click this link to verify your identity: https://secure-verify.com",
    "Use your login credentials to verify your account.",
    "Your account will be suspended if you don't verify within 24 hours.",
]

def run_test_scenario(client: MockScannerAPIClient, 
                     conversation_id: str,
                     messages: list,
                     delay: float = 1.0):
    """
    Run a test scenario.
    
    Args:
        client: MockScannerAPIClient instance
        conversation_id: Unique conversation ID
        messages: List of messages to send
        delay: Delay between messages in seconds
    """
    print(f"\n{'='*60}")
    print(f"Running scenario: {conversation_id}")
    print(f"{'='*60}\n")
    
    for i, message in enumerate(messages):
        print(f"[Message {i+1}] Scammer: {message}")
        
        response = client.send_message(conversation_id, message)
        
        if response.get('success'):
            if response.get('agent_response'):
                print(f"[Agent Response] {response['agent_response']}\n")
            
            print(f"Scam Detected: {response.get('scam_detected')}")
            print(f"Agent Engaged: {response.get('agent_engaged')}")
            print(f"Confidence: {response.get('engagement_metrics', {}).get('scam_confidence', 'N/A')}")
            print(f"Turns: {response.get('engagement_metrics', {}).get('conversation_turns', 'N/A')}\n")
        else:
            print(f"Error: {response.get('error', 'Unknown error')}\n")
        
        time.sleep(delay)
    
    # Get final summary
    final = client.get_conversation(conversation_id)
    print(f"\n{'='*60}")
    print("Final Summary:")
    print(f"{'='*60}")
    print(f"Scam Detected: {final.get('scam_detected')}")
    print(f"Agent Engaged: {final.get('agent_engaged')}")
    print(f"Total Turns: {final.get('metrics', {}).get('conversation_turns')}")
    
    intel = final.get('extracted_intelligence', {})
    print(f"\nExtracted Intelligence:")
    print(f"  Bank Accounts: {intel.get('bank_accounts', [])}")
    print(f"  UPI IDs: {intel.get('upi_ids', [])}")
    print(f"  Phishing URLs: {intel.get('phishing_urls', [])}")
    print(f"  Other: {intel.get('other_patterns', [])}\n")

if __name__ == '__main__':
    # Initialize client
    client = MockScannerAPIClient(
        honeypot_api_url="http://localhost:5000",
        api_key="your-secret-api-key-change-me"
    )
    
    # Run test scenarios
    run_test_scenario(client, "banking-scam-test-1", BANKING_SCAM_SCENARIO)
    time.sleep(2)
    
    run_test_scenario(client, "reward-scam-test-1", REWARD_SCAM_SCENARIO)
    time.sleep(2)
    
    run_test_scenario(client, "phishing-test-1", PHISHING_SCENARIO)
    
    print("\n" + "="*60)
    print("Test scenarios completed!")
    print("="*60)
