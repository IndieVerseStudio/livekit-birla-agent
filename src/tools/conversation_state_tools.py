"""
Conversation State Tools
LiveKit function tools for agents to access and manipulate conversation state.
Provides detailed state access, updates, and error recovery.
"""

from typing import Dict, Any, Optional
from livekit.agents import function_tool, RunContext
from utils.conversation_state import (
    get_state_manager,
    ConversationMode,
    FlowStep
)
from utils.conversation_mode_classifier import get_mode_classifier


@function_tool()
async def get_conversation_state_tool(context: RunContext) -> Dict[str, Any]:
    """
    Get detailed conversation state for current session.
    
    Use this when you need to check:
    - What step you're on in the flow
    - What data has been collected (opus_id, name, etc.)
    - What the customer's issue is (intent)
    - Error recovery information
    
    Returns:
        Complete state dictionary with all conversation context
    """
    # Get session ID from context (room name)
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state_manager = get_state_manager()
    state = state_manager.get_state(session_id)
    
    if not state:
        return {
            "success": False,
            "error": "No state found for this session",
            "session_id": session_id
        }
    
    return {
        "success": True,
        "state": state
    }


@function_tool()
async def update_conversation_mode_tool(
    context: RunContext,
    new_mode: str,
    reason: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update the conversation mode.
    
    Use this when conversation shifts to a different mode:
    - GREETING: Initial hello, small talk
    - PROBLEM_STATEMENT: User describing issue
    - PROBLEM_SOLVING: Actively working on solution
    - CLARIFICATION: User needs explanation
    - OFF_TOPIC: User asked unrelated question
    - CLOSING: Wrapping up conversation
    
    Args:
        new_mode: New conversation mode (e.g., "PROBLEM_SOLVING")
        reason: Optional reason for mode change
        
    Returns:
        Updated state confirmation
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    # Validate mode
    try:
        mode = ConversationMode(new_mode)
    except ValueError:
        return {
            "success": False,
            "error": f"Invalid mode: {new_mode}. Valid modes: {[m.value for m in ConversationMode]}"
        }
    
    state_manager = get_state_manager()
    updates = {"conversation_mode": mode.value}
    
    if reason:
        updates["last_mode_change_reason"] = reason
    
    state = state_manager.update_state(session_id, updates)
    
    # Add to history
    state_manager.add_to_history_summary(
        session_id,
        f"Mode changed to {mode.value}" + (f": {reason}" if reason else "")
    )
    
    return {
        "success": True,
        "new_mode": mode.value,
        "message": f"Conversation mode updated to {mode.value}"
    }


@function_tool()
async def transition_flow_step_tool(
    context: RunContext,
    new_step: str,
    mark_completed: bool = True
) -> Dict[str, Any]:
    """
    Transition to a new step in the conversation flow.
    
    Use this when moving between steps like:
    - IDENTITY_VERIFICATION
    - DATA_COLLECTION
    - PROCESSING
    - RESOLUTION
    - CLOSURE
    
    Args:
        new_step: New flow step to transition to
        mark_completed: Whether to mark current step as completed (default: True)
        
    Returns:
        Updated state with new step
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state_manager = get_state_manager()
    state = state_manager.transition_step(session_id, new_step, mark_completed)
    
    # Add to history
    state_manager.add_to_history_summary(session_id, f"Moved to step: {new_step}")
    
    return {
        "success": True,
        "new_step": new_step,
        "completed_steps": state.get("flow_state", {}).get("completed_steps", []),
        "message": f"Transitioned to {new_step}"
    }


@function_tool()
async def update_customer_data_tool(
    context: RunContext,
    opus_id: Optional[str] = None,
    phone: Optional[str] = None,
    name: Optional[str] = None,
    user_type: Optional[str] = None
) -> Dict[str, Any]:
    """
    Update collected customer data in state.
    
    Call this after successfully identifying customer or collecting their information.
    
    Args:
        opus_id: Customer's Opus ID (e.g., "PC-034567")
        phone: Customer's phone number
        name: Customer's name
        user_type: "PAINTER" or "CONTRACTOR"
        
    Returns:
        Updated state confirmation
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state_manager = get_state_manager()
    
    customer_updates = {}
    if opus_id:
        customer_updates["opus_id"] = opus_id
    if phone:
        customer_updates["phone"] = phone
    if name:
        customer_updates["name"] = name
    if user_type:
        customer_updates["user_type"] = user_type.upper()
    
    updates = {"customer_data": customer_updates}
    state = state_manager.update_state(session_id, updates, merge=True)
    
    # Add to history
    collected = ", ".join([f"{k}={v}" for k, v in customer_updates.items()])
    state_manager.add_to_history_summary(session_id, f"Collected customer data: {collected}")
    
    return {
        "success": True,
        "customer_data": state.get("customer_data", {}),
        "message": "Customer data updated successfully"
    }


@function_tool()
async def record_agent_action_tool(
    context: RunContext,
    action: str,
    details: Optional[str] = None
) -> Dict[str, Any]:
    """
    Record what action the agent just took.
    
    Use this to track agent behavior for better context awareness.
    Examples: "ASKED_FOR_OPUS_ID", "EXPLAINED_TDS", "CREATED_COMPLAINT"
    
    Args:
        action: Action taken (e.g., "ASKED_FOR_OPUS_ID")
        details: Optional additional details
        
    Returns:
        Confirmation
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state_manager = get_state_manager()
    updates = {"last_agent_action": action}
    
    if details:
        updates["last_agent_action_details"] = details
    
    state_manager.update_state(session_id, updates)
    
    return {
        "success": True,
        "action": action,
        "message": "Agent action recorded"
    }


@function_tool()
async def handle_confusion_tool(
    context: RunContext,
    reason: str,
    user_input: Optional[str] = None
) -> Dict[str, Any]:
    """
    Call this when you're confused or unable to proceed.
    
    This tool provides recovery guidance based on:
    - How many times you've been confused
    - What step you're on
    - What the user just said
    
    Use this instead of staying silent or giving up!
    
    Args:
        reason: Why you're confused (e.g., "User input unclear", "Tool failed")
        user_input: What the user said that confused you
        
    Returns:
        Recovery strategy and suggested response
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state_manager = get_state_manager()
    state = state_manager.get_state(session_id)
    
    if not state:
        return {
            "success": True,
            "strategy": "CLARIFY",
            "message": "क्षमा कीजिए, कृपया अपनी बात फिर से बताइए?",
            "guidance": "Ask user to repeat in simpler terms"
        }
    
    # Record the confusion
    state_manager.record_error(session_id, "confusion", reason)
    
    error_recovery = state.get("error_recovery", {})
    confusion_count = error_recovery.get("confusion_count", 0)
    
    # Determine recovery strategy based on confusion count
    if confusion_count >= 3:
        strategy = "ESCALATE"
        message = "मुझे खेद है, मैं आपकी समस्या को पूरी तरह समझ नहीं पा रही हूं। क्या मैं इसे अपने supervisor के पास भेज दूं?"
        guidance = "Multiple confusion incidents. Offer to escalate or create enquiry for callback."
    elif confusion_count == 2:
        strategy = "SIMPLIFY"
        message = "मुझे माफ कीजिए, शायद मैं सही से समझ नहीं पाई। क्या आप simple words में अपनी problem बता सकते हैं?"
        guidance = "Second confusion. Ask for simpler explanation, be very explicit about what you need."
    else:
        strategy = "CLARIFY"
        message = "क्षमा कीजिए, कृपया अपनी बात फिर से बताइए?"
        guidance = "First confusion. Politely ask to repeat, maybe rephrase your question."
    
    # Add context about current step
    current_step = state.get("flow_state", {}).get("step")
    if current_step:
        guidance += f" You're currently at step: {current_step}"
    
    return {
        "success": True,
        "strategy": strategy,
        "message": message,
        "guidance": guidance,
        "confusion_count": confusion_count,
        "reason": reason
    }


@function_tool()
async def classify_and_update_mode_tool(
    context: RunContext,
    user_input: str
) -> Dict[str, Any]:
    """
    Automatically classify conversation mode from user input and update state.
    
    This combines mode classification with state update in one call.
    Use at the start of processing user input to determine how to respond.
    
    Args:
        user_input: What the user just said
        
    Returns:
        Detected mode, confidence, and behavioral guidance
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state_manager = get_state_manager()
    mode_classifier = get_mode_classifier()
    
    # Get current state for context
    state = state_manager.get_state(session_id)
    current_mode = state.get("conversation_mode") if state else None
    last_action = state.get("last_agent_action") if state else None
    
    # Classify mode
    detected_mode, confidence = mode_classifier.classify_mode(
        user_input,
        current_mode,
        last_action
    )
    
    # Update state
    updates = {
        "conversation_mode": detected_mode,
        "last_user_input": user_input
    }
    state_manager.update_state(session_id, updates)
    
    # Get guidance
    guidance = mode_classifier.get_mode_guidance(detected_mode)
    should_classify_intent = mode_classifier.should_classify_intent(detected_mode)
    
    return {
        "success": True,
        "mode": detected_mode,
        "confidence": confidence,
        "guidance": guidance,
        "should_classify_intent": should_classify_intent,
        "message": f"Mode detected: {detected_mode} (confidence: {confidence:.2f})"
    }


@function_tool()
async def reset_error_recovery_tool(context: RunContext) -> Dict[str, Any]:
    """
    Reset error counters after successful recovery.
    
    Call this when conversation is back on track to clear error history.
    
    Returns:
        Confirmation of reset
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state_manager = get_state_manager()
    state = state_manager.reset_error_count(session_id)
    
    return {
        "success": True,
        "message": "Error counters reset successfully"
    }

