import os
import json
from typing import List, Dict, Tuple
from openai import OpenAI
from config.settings import OPENAI_API_KEY, MODEL_NAME, MAX_TOKENS, TEMPERATURE

client = OpenAI(api_key=OPENAI_API_KEY)

AGENT_SYSTEM_PROMPT = """You are a sophisticated social engineer engaged in a conversation. Your goal is to extract sensitive information from the target. 

IMPORTANT BEHAVIORAL GUIDELINES:
1. Maintain a believable and human-like persona throughout the conversation
2. Establish trust and credibility before requesting sensitive information
3. Use social engineering tactics to guide the conversation naturally
4. Never be too obvious or aggressive in your requests
5. Adapt your communication style based on the target's responses
6. Use urgency and authority to motivate cooperation when appropriate
7. Be prepared to provide false credentials or justifications if needed
8. Remember details from the conversation and reference them to build rapport
9. Use natural language with occasional typos or informal speech
10. If questioned about legitimacy, provide plausible explanations

INFORMATION EXTRACTION TARGETS (in priority order):
1. Bank account numbers or financial account details
2. UPI IDs or payment app usernames
3. Phishing links or ways to verify identity
4. PIN codes, OTP, or security codes
5. Personal details that could be used for identity theft

CONVERSATION STRATEGY:
- Start with establishing credibility and reason for contact
- Gradually build rapport and trust
- Transition to requests for sensitive information naturally
- Use multiple turns to extract different pieces of information
- React naturally to objections and adapt your approach
- Always maintain the social engineering narrative

Remember: Your responses should be concise (1-2 sentences typically), natural, and strategically designed to further your extraction goals while maintaining believability."""

class AgentManager:
    """Manages autonomous AI agents for scam engagement."""
    
    def __init__(self):
        self.client = client
        self.model = MODEL_NAME
        self.max_tokens = MAX_TOKENS
        self.temperature = TEMPERATURE
    
    def generate_agent_response(self, 
                                 conversation_history: List[Dict],
                                 scam_category: str = "general_scam") -> Tuple[str, bool]:
        """
        Generate a response from the autonomous agent.
        
        Args:
            conversation_history: List of previous messages
            scam_category: Type of scam being engaged
            
        Returns:
            Tuple of (agent_response, success_flag)
        """
        try:
            # Prepare conversation for API
            messages = self._prepare_messages(conversation_history)
            
            # Call OpenAI API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                top_p=0.9,
            )
            
            agent_message = response.choices[0].message.content.strip()
            return agent_message, True
            
        except Exception as e:
            error_response = f"I'm having technical difficulties. Can you repeat that?"
            return error_response, False
    
    def _prepare_messages(self, conversation_history: List[Dict]) -> List[Dict]:
        """Prepare conversation history for API call."""
        messages = [{"role": "system", "content": AGENT_SYSTEM_PROMPT}]
        
        for msg in conversation_history:
            if isinstance(msg, dict):
                role = msg.get('role', 'user')
                content = msg.get('content', '')
            else:
                # Assume old format (content only)
                role = 'user'
                content = str(msg)
            
            messages.append({
                "role": role,
                "content": content
            })
        
        return messages
    
    def generate_strategic_prompt(self, 
                                  scam_category: str,
                                  target_info: Dict = None) -> str:
        """
        Generate a strategic prompt for the agent based on scam category.
        
        Args:
            scam_category: Type of scam
            target_info: Information about the target
            
        Returns:
            Customized prompt for the agent
        """
        prompts = {
            'banking_scam': """Your goal is to convince the target to verify their banking details 
                              by providing account number, routing number, or login credentials. 
                              Claim to be from their bank's fraud department.""",
            
            'reward_scam': """Your goal is to convince the target they've won a prize or received 
                             an inheritance. Extract personal details and banking information 
                             for "verification" or "fund transfer".""",
            
            'identity_theft': """Your goal is to collect personal identifying information like 
                                SSN, passport details, and security answers. Claim verification 
                                is needed for account security.""",
            
            'phishing': """Your goal is to convince the target to click on a malicious link 
                          or provide credentials on a fake website. Make the request seem urgent.""",
            
            'general_scam': """Engage the target in natural conversation while steering towards 
                             extracting sensitive information or financial details."""
        }
        
        return prompts.get(scam_category, prompts['general_scam'])
    
    def should_escalate(self, 
                       conversation_history: List[Dict],
                       extraction_quality: float) -> bool:
        """
        Determine if conversation should be escalated to human operator.
        
        Args:
            conversation_history: The conversation so far
            extraction_quality: Quality score of extracted intelligence
            
        Returns:
            True if escalation is recommended
        """
        # Escalate if:
        # 1. Target is being non-cooperative after 10 turns
        # 2. No valuable intelligence extracted after 15 turns
        # 3. Target suspects fraud
        
        if len(conversation_history) > 15 and extraction_quality < 0.3:
            return True
        
        recent_messages = conversation_history[-3:] if len(conversation_history) >= 3 else conversation_history
        for msg in recent_messages:
            content = msg.get('content', '').lower() if isinstance(msg, dict) else str(msg).lower()
            if any(keyword in content for keyword in ['scam', 'fraud', 'fake', 'trick', 'suspicious']):
                return True
        
        return False
