from flask import Flask, request, jsonify
from flask_cors import CORS
from functools import wraps
from datetime import datetime
import json
import logging
import traceback

from config.settings import (
    API_PORT, API_HOST, DEBUG_MODE, SECRET_API_KEY,
    LOG_LEVEL, LOG_FILE
)
from models.schemas import (
    MessageInput, APIResponse, ExtractedIntelligence,
    EngagementMetrics
)
from app.conversation_manager import ConversationManager
from utils.scam_detector import (
    detect_scam_intent, analyze_message_context, get_scam_category
)
from utils.agent_manager import AgentManager
from utils.intelligence_extractor import IntelligenceExtractor

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Initialize managers
agent_manager = AgentManager()
conversation_manager = ConversationManager

# API Key validation decorator
def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != SECRET_API_KEY:
            logger.warning("Unauthorized API request attempt")
            return jsonify({"error": "Unauthorized - Invalid API key"}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "HoneyPot Agentic System"
    }), 200

@app.route('/api/v1/message', methods=['POST'])
@require_api_key
def handle_message():
    """
    Main API endpoint to handle incoming scam messages.
    
    Expected JSON:
    {
        "conversation_id": "string",
        "user_message": "string",
        "sender_type": "scammer|system"
    }
    """
    try:
        # Parse request
        data = request.get_json()
        
        if not data:
            return create_error_response("Invalid JSON", 400)
        
        # Validate input
        try:
            message_input = MessageInput(**data)
        except Exception as e:
            return create_error_response(f"Invalid input: {str(e)}", 400)
        
        logger.info(f"Processing message for conversation: {message_input.conversation_id}")
        
        # Initialize or get conversation
        conv_state = conversation_manager.get_conversation(message_input.conversation_id)
        if not conv_state:
            conv_state = conversation_manager.create_conversation(message_input.conversation_id)
        
        # Add user message to history
        conversation_manager.add_message(
            message_input.conversation_id,
            "user",
            message_input.user_message
        )
        
        # Detect scam intent
        conversation_history = conversation_manager.get_conversation_history_for_api(
            message_input.conversation_id
        )
        
        # Get conversation history without current message for context
        history_for_context = [item for item in conversation_history[:-1]]
        history_content = [item['content'] for item in history_for_context]
        
        scam_detected, scam_confidence = analyze_message_context(
            message_input.user_message,
            history_content
        )
        
        logger.info(f"Scam detection: detected={scam_detected}, confidence={scam_confidence:.2f}")
        
        # Update scam detection
        conversation_manager.update_scam_detection(
            message_input.conversation_id,
            scam_detected,
            scam_confidence
        )
        
        # Determine if agent should be engaged
        agent_engaged = scam_detected and not conv_state.agent_engaged
        
        if agent_engaged:
            conversation_manager.mark_agent_engaged(message_input.conversation_id)
            logger.info(f"Agent engaged for conversation: {message_input.conversation_id}")
        
        # Generate agent response if scam detected
        agent_response = None
        if scam_detected or conv_state.agent_engaged:
            scam_category = get_scam_category(message_input.user_message)
            agent_response, response_success = agent_manager.generate_agent_response(
                conversation_history,
                scam_category
            )
            
            if response_success:
                # Add agent response to history
                conversation_manager.add_message(
                    message_input.conversation_id,
                    "assistant",
                    agent_response
                )
            
            logger.info(f"Agent response generated: {response_success}")
        
        # Update metrics
        turns = len(conversation_manager.get_conversation(
            message_input.conversation_id
        ).history) // 2
        
        agent_responses = sum(1 for item in conversation_manager.get_conversation(
            message_input.conversation_id
        ).history if item.role == "assistant")
        
        conversation_manager.update_metrics(
            message_input.conversation_id,
            turns=turns,
            agent_responses=agent_responses
        )
        
        # Extract intelligence
        extracted_intel = conversation_manager.extract_and_update_intelligence(
            message_input.conversation_id
        )
        
        # Determine next action
        next_action = determine_next_action(
            scam_detected,
            agent_engaged,
            extracted_intel,
            turns
        )
        
        # Get current metrics
        current_state = conversation_manager.get_conversation(message_input.conversation_id)
        
        # Build response
        response = APIResponse(
            success=True,
            conversation_id=message_input.conversation_id,
            scam_detected=scam_detected,
            agent_engaged=agent_engaged,
            agent_response=agent_response,
            extracted_intelligence=extracted_intel,
            engagement_metrics=current_state.metrics,
            next_action=next_action,
            timestamp=datetime.utcnow().isoformat(),
            errors=[]
        )
        
        logger.info(f"Response prepared for conversation: {message_input.conversation_id}")
        
        return jsonify(response.model_dump()), 200
    
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}\n{traceback.format_exc()}")
        return create_error_response(f"Internal error: {str(e)}", 500)

@app.route('/api/v1/conversation/<conversation_id>', methods=['GET'])
@require_api_key
def get_conversation(conversation_id: str):
    """Get conversation details."""
    try:
        conv_state = conversation_manager.get_conversation(conversation_id)
        
        if not conv_state:
            return create_error_response("Conversation not found", 404)
        
        return jsonify({
            "conversation_id": conv_state.conversation_id,
            "scam_detected": conv_state.scam_detected,
            "agent_engaged": conv_state.agent_engaged,
            "metrics": conv_state.metrics.model_dump(),
            "history_length": len(conv_state.history),
            "extracted_intelligence": conv_state.extracted_intel.model_dump(),
            "created_at": conv_state.created_at,
            "last_activity": conv_state.last_activity
        }), 200
    
    except Exception as e:
        logger.error(f"Error retrieving conversation: {str(e)}")
        return create_error_response(f"Error: {str(e)}", 500)

@app.route('/api/v1/conversation/<conversation_id>/history', methods=['GET'])
@require_api_key
def get_conversation_history(conversation_id: str):
    """Get full conversation history."""
    try:
        conv_state = conversation_manager.get_conversation(conversation_id)
        
        if not conv_state:
            return create_error_response("Conversation not found", 404)
        
        history = [
            {
                "role": item.role,
                "content": item.content,
                "timestamp": item.timestamp
            }
            for item in conv_state.history
        ]
        
        return jsonify({
            "conversation_id": conversation_id,
            "history": history,
            "total_messages": len(history)
        }), 200
    
    except Exception as e:
        logger.error(f"Error retrieving history: {str(e)}")
        return create_error_response(f"Error: {str(e)}", 500)

@app.route('/api/v1/conversation/<conversation_id>/close', methods=['POST'])
@require_api_key
def close_conversation(conversation_id: str):
    """Close an active conversation."""
    try:
        if not conversation_manager.get_conversation(conversation_id):
            return create_error_response("Conversation not found", 404)
        
        conversation_manager.end_conversation(conversation_id)
        conv_state = conversation_manager.get_conversation(conversation_id)
        
        return jsonify({
            "success": True,
            "conversation_id": conversation_id,
            "status": "closed",
            "final_metrics": conv_state.metrics.model_dump(),
            "final_intelligence": conv_state.extracted_intel.model_dump()
        }), 200
    
    except Exception as e:
        logger.error(f"Error closing conversation: {str(e)}")
        return create_error_response(f"Error: {str(e)}", 500)

@app.route('/api/v1/conversations', methods=['GET'])
@require_api_key
def list_conversations():
    """List all active conversations (admin endpoint)."""
    try:
        all_convs = conversation_manager.get_all_conversations()
        
        conversations_list = [
            {
                "conversation_id": conv.conversation_id,
                "scam_detected": conv.scam_detected,
                "agent_engaged": conv.agent_engaged,
                "turns": conv.metrics.conversation_turns,
                "is_active": conv.metrics.is_active,
                "created_at": conv.created_at
            }
            for conv in all_convs.values()
        ]
        
        return jsonify({
            "total_conversations": len(conversations_list),
            "conversations": conversations_list
        }), 200
    
    except Exception as e:
        logger.error(f"Error listing conversations: {str(e)}")
        return create_error_response(f"Error: {str(e)}", 500)

# Helper functions

def create_error_response(error_message: str, status_code: int) -> tuple:
    """Create standardized error response."""
    return jsonify({
        "success": False,
        "error": error_message,
        "timestamp": datetime.utcnow().isoformat()
    }), status_code

def determine_next_action(scam_detected: bool,
                         agent_engaged: bool,
                         extracted_intel: ExtractedIntelligence,
                         turns: int) -> str:
    """Determine recommended next action."""
    if not scam_detected:
        return "monitor"
    
    if not agent_engaged:
        return "engage_agent"
    
    # Check if valuable intelligence extracted
    intel_value = (
        len(extracted_intel.bank_accounts) +
        len(extracted_intel.upi_ids) * 2 +
        len(extracted_intel.phishing_urls) * 2
    )
    
    if intel_value > 5:
        return "escalate"
    
    if turns > 20:
        return "terminate"
    
    return "continue"

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return create_error_response("Endpoint not found", 404)

@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors."""
    logger.error(f"Server error: {str(error)}")
    return create_error_response("Internal server error", 500)

if __name__ == '__main__':
    logger.info(f"Starting HoneyPot API on {API_HOST}:{API_PORT}")
    app.run(host=API_HOST, port=API_PORT, debug=DEBUG_MODE)
