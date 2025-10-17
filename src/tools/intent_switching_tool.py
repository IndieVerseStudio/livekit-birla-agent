"""
Intent Switching Tool
Handles mid-conversation intent switching when user mentions a different problem.
"""

from typing import Dict, Any, Optional
from livekit.agents import function_tool, RunContext
from utils.conversation_state import get_conversation_state, update_conversation_state, get_state_manager


@function_tool()
async def detect_intent_switch_tool(
    context: RunContext,
    user_input: str,
    detected_new_intent: str,
    confidence: float
) -> Dict[str, Any]:
    """
    Call this when you detect user is hinting at a DIFFERENT problem than current intent.
    
    Use this when:
    - User mentions a new issue while discussing current problem
    - User says something like "aur ek problem hai" or "kyc bhi nahi ho raha"
    - You detect keywords for a different intent while solving current issue
    
    This tool will:
    1. Check if new intent is different from current
    2. Provide Hindi message to ask user if they want to switch
    3. Update state to track potential switch
    
    Args:
        user_input: What user just said that hints at new intent
        detected_new_intent: The new intent you detected (QR_SCANNING, KYC_APPROVAL, etc.)
        confidence: Your confidence in this detection (0.0 to 1.0)
        
    Returns:
        - should_ask_user: True if you should offer to switch
        - ask_message: Hindi message to ask user about switching
        - new_intent: The detected new intent
        
    Example usage:
        User currently on QR_SCANNING issue says: "Waise mere KYC bhi pending hai"
        → Call: detect_intent_switch_tool(user_input, "KYC_APPROVAL", 0.8)
        → Get ask_message to offer switching
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state = get_conversation_state(session_id)
    current_intent = state.get("current_intent") if state else None
    
    # If no current intent or same intent, don't switch
    if not current_intent or current_intent == detected_new_intent:
        return {
            "should_ask_user": False,
            "reason": "Same intent or no current intent",
            "current_intent": current_intent,
            "new_intent": detected_new_intent
        }
    
    # Map intents to Hindi problem names
    intent_names = {
        "QR_SCANNING": "QR code scan",
        "KYC_APPROVAL": "KYC approval",
        "POINT_REDEMPTION": "points redeem",
        "ACCOUNT_BLOCKED": "account block",
        "TDS_ENQUIRY": "TDS / kam paise"
    }
    
    current_problem = intent_names.get(current_intent, "current problem")
    new_problem = intent_names.get(detected_new_intent, "new problem")
    
    # Generate ask message based on confidence
    if confidence >= 0.7:
        ask_message = f"मैं देख रही हूं कि आप {new_problem} की problem भी mention कर रहे हैं। क्या पहले {current_problem} solve करें या आप {new_problem} में help चाहते हैं?"
    else:
        ask_message = f"क्या आप {new_problem} के बारे में भी बात कर रहे हैं? या {current_problem} पर focus करें?"
    
    # Track potential switch in state
    manager = get_state_manager()
    manager.add_to_history_summary(
        session_id,
        f"Detected potential intent switch: {current_intent} → {detected_new_intent} (confidence: {confidence})"
    )
    
    # Store pending switch
    update_conversation_state(session_id, {
        "pending_intent_switch": {
            "from_intent": current_intent,
            "to_intent": detected_new_intent,
            "confidence": confidence,
            "user_input": user_input
        }
    }, merge=True)
    
    return {
        "should_ask_user": True,
        "ask_message": ask_message,
        "current_intent": current_intent,
        "new_intent": detected_new_intent,
        "confidence": confidence,
        "guidance": f"Ask user if they want to switch from {current_problem} to {new_problem}. Wait for their response."
    }


@function_tool()
async def confirm_intent_switch_tool(
    context: RunContext,
    user_confirmed: bool,
    switch_to_intent: Optional[str] = None
) -> Dict[str, Any]:
    """
    Call this after user responds to intent switch question.
    
    Use this when:
    - You offered to switch intents using detect_intent_switch_tool()
    - User responded YES or NO
    
    Args:
        user_confirmed: True if user wants to switch, False if they want to continue current intent
        switch_to_intent: (Optional) The intent to switch to. If not provided, uses pending_intent_switch from state
        
    Returns:
        - switched: True if intent was switched
        - new_intent: The new active intent
        - message: Confirmation message to tell user
        - action: What to do next
        
    Example:
        User says "Haan, pehle KYC solve karo"
        → Call: confirm_intent_switch_tool(user_confirmed=True)
        → Intent switches to KYC_APPROVAL
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state = get_conversation_state(session_id)
    if not state:
        return {"success": False, "error": "No state found"}
    
    current_intent = state.get("current_intent")
    pending_switch = state.get("pending_intent_switch", {})
    
    if not user_confirmed:
        # User wants to continue with current intent
        # Clear pending switch
        update_conversation_state(session_id, {
            "pending_intent_switch": None
        }, merge=True)
        
        manager = get_state_manager()
        manager.add_to_history_summary(session_id, f"User declined intent switch, continuing with {current_intent}")
        
        return {
            "switched": False,
            "current_intent": current_intent,
            "message": "ठीक है, तो हम आपकी current problem solve करते हैं।",
            "action": "Continue with current intent flow"
        }
    
    # User wants to switch
    new_intent = switch_to_intent or pending_switch.get("to_intent")
    
    if not new_intent:
        return {
            "success": False,
            "error": "No intent to switch to",
            "message": "क्षमा कीजिए, कौनसी problem solve करनी है?"
        }
    
    old_intent = current_intent
    
    # Update intent in state
    update_conversation_state(session_id, {
        "current_intent": new_intent,
        "previous_intent": old_intent,
        "pending_intent_switch": None,
        "intent_switched_at_turn": state.get("turn_count", 0)
    }, merge=True)
    
    # Reset flow state for new intent
    update_conversation_state(session_id, {
        "flow_state": {
            "step": "INTENT_SPECIFIC_START",
            "completed_steps": state.get("flow_state", {}).get("completed_steps", []),
            "data": {}
        }
    }, merge=True)
    
    manager = get_state_manager()
    manager.add_to_history_summary(session_id, f"Intent switched: {old_intent} → {new_intent}")
    
    # Map intents to Hindi names
    intent_names = {
        "QR_SCANNING": "QR code scan",
        "KYC_APPROVAL": "KYC approval",
        "POINT_REDEMPTION": "points redeem",
        "ACCOUNT_BLOCKED": "account block",
        "TDS_ENQUIRY": "TDS"
    }
    
    new_problem = intent_names.get(new_intent, "new problem")
    
    return {
        "switched": True,
        "old_intent": old_intent,
        "new_intent": new_intent,
        "message": f"बिल्कुल, तो अब हम {new_problem} की problem solve करते हैं।",
        "action": f"Load instructions for {new_intent} and start that flow. Prerequisites are already complete.",
        "guidance": f"Now follow the flow for {new_intent}. Customer data is already collected, skip identity verification."
    }


@function_tool()
async def offer_additional_help_tool(
    context: RunContext,
    current_issue_resolved: bool
) -> Dict[str, Any]:
    """
    Call this when current issue is resolved to check if user has other problems.
    
    Use this:
    - After successfully resolving current intent
    - Before closing the conversation
    - To check if user wants help with anything else
    
    Args:
        current_issue_resolved: True if current issue was successfully resolved
        
    Returns:
        - ask_message: Message to ask user about other issues
        - current_intent: The intent just resolved
        - guidance: What to do based on user's response
        
    Example:
        After resolving QR_SCANNING issue
        → Call: offer_additional_help_tool(current_issue_resolved=True)
        → Get message to ask if user has other issues
    """
    session_id = context.room.name if hasattr(context, 'room') else "default"
    
    state = get_conversation_state(session_id)
    current_intent = state.get("current_intent") if state else None
    
    if current_issue_resolved:
        ask_message = "बहुत अच्छा! क्या कोई और problem है जिसमें मैं आपकी help कर सकती हूं?"
        guidance = "If user mentions another issue, use detect_intent_switch_tool() to identify and offer to help. If user says no, proceed to closure."
    else:
        ask_message = "क्या इस issue के अलावा कोई और problem है?"
        guidance = "If user mentions another issue, note it down and offer to help after resolving current issue. Or offer to switch if current issue can't be resolved immediately."
    
    return {
        "ask_message": ask_message,
        "current_intent": current_intent,
        "resolved": current_issue_resolved,
        "guidance": guidance
    }

