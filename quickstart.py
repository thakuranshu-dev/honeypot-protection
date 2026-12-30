"""
Quick start guide and API client for HoneyPot System
"""
import requests
import json
from typing import Optional

class HoneyPotClient:
    """Simple client for HoneyPot API."""
    
    def __init__(self, base_url: str = "http://localhost:5000", api_key: str = ""):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.headers = {
            'X-API-Key': api_key,
            'Content-Type': 'application/json'
        }
    
    def send_message(self, conversation_id: str, message: str) -> dict:
        """Send a message and get response."""
        payload = {
            "conversation_id": conversation_id,
            "user_message": message,
            "sender_type": "scammer"
        }
        response = requests.post(
            f"{self.base_url}/api/v1/message",
            json=payload,
            headers=self.headers
        )
        return response.json()
    
    def get_status(self, conversation_id: str) -> dict:
        """Get conversation status."""
        response = requests.get(
            f"{self.base_url}/api/v1/conversation/{conversation_id}",
            headers=self.headers
        )
        return response.json()
    
    def close(self, conversation_id: str) -> dict:
        """Close a conversation."""
        response = requests.post(
            f"{self.base_url}/api/v1/conversation/{conversation_id}/close",
            headers=self.headers
        )
        return response.json()

def run_quick_demo():
    """Run a quick demo."""
    print("\n" + "="*60)
    print("HoneyPot Agentic System - Quick Demo")
    print("="*60 + "\n")
    
    # Initialize client
    client = HoneyPotClient(
        base_url="http://localhost:5000",
        api_key="your-secret-api-key-change-me"
    )
    
    # Simulate a banking scam conversation
    conversation_id = "demo-banking-scam-1"
    
    messages = [
        "Hi, this is your bank calling. We detected unauthorized access to your account.",
        "We need you to verify your account details immediately for security.",
        "Can you provide your account number and routing number?"
    ]
    
    print(f"Conversation ID: {conversation_id}\n")
    
    for i, msg in enumerate(messages):
        print(f"Message {i+1} (Scammer):")
        print(f"  {msg}\n")
        
        try:
            response = client.send_message(conversation_id, msg)
            
            if response.get('success'):
                print(f"Response:")
                print(f"  Scam Detected: {response.get('scam_detected')}")
                print(f"  Agent Engaged: {response.get('agent_engaged')}")
                
                if response.get('agent_response'):
                    print(f"  Agent: {response['agent_response']}")
                
                metrics = response.get('engagement_metrics', {})
                print(f"  Metrics:")
                print(f"    - Turns: {metrics.get('conversation_turns')}")
                print(f"    - Confidence: {metrics.get('scam_confidence', 0):.2%}")
                print(f"    - Duration: {metrics.get('engagement_duration')}s\n")
            else:
                print(f"Error: {response.get('error')}\n")
        
        except Exception as e:
            print(f"Error communicating with API: {str(e)}\n")
    
    # Get final summary
    try:
        status = client.get_status(conversation_id)
        if 'scam_detected' in status:
            intel = status.get('extracted_intelligence', {})
            print(f"Final Intelligence Extracted:")
            print(f"  Bank Accounts: {intel.get('bank_accounts', [])}")
            print(f"  UPI IDs: {intel.get('upi_ids', [])}")
            print(f"  URLs: {intel.get('phishing_urls', [])}")
    except Exception as e:
        print(f"Could not retrieve final status: {str(e)}")
    
    print("\n" + "="*60)
    print("Demo Complete")
    print("="*60 + "\n")

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        run_quick_demo()
    else:
        print("Usage: python quickstart.py demo")
