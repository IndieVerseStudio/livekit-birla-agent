# Conversation State Management Guide

## Overview

The conversation state management system provides intelligent context tracking for the Birla Opus voice agent. It replaces rigid script-based prompts with flexible, state-aware conversations.

## Key Components

### 1. State Manager (`src/utils/conversation_state.py`)

Manages conversation state with file-based JSON persistence.

**State Schema:**
```json
{
  "session_id": "room_name",
  "conversation_mode": "PROBLEM_SOLVING",
  "current_intent": "QR_SCANNING",
  "flow_state": {
    "step": "CODE_COLLECTION",
    "completed_steps": ["GREETING", "IDENTITY_VERIFICATION"],
    "data": {}
  },
  "customer_data": {
    "opus_id": "PC-034567",
    "name": "Arjun Singh",
    "user_type": "CONTRACTOR"
  },
  "last_agent_action": "ASKED_FOR_QR_CODE",
  "turn_count": 5,
  "error_recovery": {
    "empty_response_count": 0,
    "confusion_count": 0,
    "recovery_attempts": 0
  }
}
```

**Key Methods:**
- `initialize_state(session_id)` - Create new session state
- `get_state(session_id)` - Retrieve current state
- `update_state(session_id, updates)` - Update state fields
- `transition_step(session_id, new_step)` - Move to next flow step
- `record_error(session_id, error_type)` - Track errors for recovery
- `cleanup_state(session_id)` - Clean up on session end

### 2. Mode Classifier (`src/utils/conversation_mode_classifier.py`)

Lightweight classifier that runs before intent classification to determine conversation mode.

**Conversation Modes:**
- `GREETING` - Initial hello, small talk
- `PROBLEM_STATEMENT` - User describing their issue
- `PROBLEM_SOLVING` - Actively working on solution
- `ANSWERING_QUESTION` - Responding to agent's question
- `PROVIDING_DATA` - Giving opus ID, phone, code
- `CLARIFICATION` - User asking for help/explanation
- `OFF_TOPIC` - Random questions (weather, cricket, etc.)
- `CLOSING` - Thanks, goodbye

**Usage:**
```python
from utils.conversation_mode_classifier import classify_conversation_mode

mode, confidence = classify_conversation_mode(
    user_input="QR code scan nahi ho raha",
    current_mode="GREETING",
    last_agent_action="OFFERED_HELP"
)
# Returns: ("PROBLEM_STATEMENT", 0.8)
```

### 3. State Injector (`src/utils/state_injector.py`)

Auto-injects conversation context into LLM calls.

**Injection Format:**
```
[CONVERSATION CONTEXT]
Mode: PROBLEM_SOLVING | Intent: QR_SCANNING | Step: CODE_COLLECTION
Customer: CONTRACTOR (Arjun Singh, PC-034567)
Last Action: You asked for QR code | Turn: 5

[Continue naturally based on user's response]
```

### 4. State Tools (`src/tools/conversation_state_tools.py`)

LiveKit function tools for agent to access and manipulate state.

**Available Tools:**
- `get_conversation_state_tool()` - Get detailed state
- `update_conversation_mode_tool(new_mode)` - Change mode
- `transition_flow_step_tool(new_step)` - Move to next step
- `update_customer_data_tool(opus_id, name, etc.)` - Save customer info
- `record_agent_action_tool(action)` - Track agent behavior
- `handle_confusion_tool(reason)` - Get recovery guidance
- `classify_and_update_mode_tool(user_input)` - Classify and update in one call
- `reset_error_recovery_tool()` - Clear error counters

## How It Works

### Initialization (Session Start)
```python
# In agent.py entrypoint
session_id = ctx.room.name
init_conversation_state(session_id)
```

### Auto-Injection (Every LLM Call)
```python
# In Assistant.__init__
contextualized_instructions = inject_context_into_instructions(
    root_instruction,
    session_id
)
```

### Agent Usage (During Conversation)
```python
# Agent automatically sees state context at top of every response
# Agent can call tools to update state:
await classify_and_update_mode_tool(user_input="code scan nahi ho raha")
await update_customer_data_tool(opus_id="PC-034567", name="Arjun Singh")
await transition_flow_step_tool(new_step="CODE_COLLECTION")
```

### Cleanup (Session End)
```python
# In agent.py shutdown callback
cleanup_conversation_state(session_id)
```

## Benefits

### 1. No More Robotic Responses
- Agent can vary phrasing naturally
- Guidelines instead of rigid scripts
- Context-aware responses

### 2. Handles Off-Topic Gracefully
- Mode classifier catches off-topic conversations
- Agent can acknowledge and redirect naturally
- No more confusion or silence

### 3. Error Recovery
- Tracks confusion and empty responses
- Provides escalation paths
- Never gets stuck silently

### 4. Smaller Prompts
- 70% reduction in prompt size
- State injected only when needed
- More efficient token usage

### 5. Better Debugging
- State files show exact conversation position
- Can replay conversations from state
- Easy to diagnose issues

## Example Conversation Flow

### User: "Namaste"
```
Mode: GREETING → PROBLEM_STATEMENT
State: Turn 1, no data collected yet
Agent: "Namaste! Birla Opus में आपका स्वागत है। मैं Anjali हूं, आज मैं आपकी क्या सहायता कर सकती हूं?"
```

### User: "Mera QR code scan nahi ho raha"
```
classify_and_update_mode_tool() → PROBLEM_STATEMENT
classify_customer_intent_tool() → QR_SCANNING
Mode: PROBLEM_STATEMENT → PROBLEM_SOLVING
Agent: "जी बिल्कुल, मैं आपकी मदद करूंगी। पहले मैं आपकी जानकारी देख लेती हूं..."
```

### User: "Waise aaj mausam kaisa hai?"
```
classify_and_update_mode_tool() → OFF_TOPIC
Agent: "अच्छा! वैसे मैं customer service के लिए हूं। क्या Birla Opus से related कोई और मदद चाहिए?"
Mode: OFF_TOPIC → PROBLEM_SOLVING (redirect)
```

### User: "Nahi thanks, bas"
```
classify_and_update_mode_tool() → CLOSING
Agent: "बहुत अच्छा! क्या कुछ और सहायता कर सकती हूं?"
User: "Nahi"
Agent: "Birla Opus के साथ जुड़े रहने के लिए धन्यवाद। आपका दिन शुभ रहे।"
```

## State File Location

State files are stored in `conversation_states/` directory:
```
conversation_states/
├── state_room123.json
├── state_room456.json
└── state_room123.json.archived (after cleanup)
```

## Best Practices

### 1. Update State Frequently
```python
# After collecting data
await update_customer_data_tool(opus_id="PC-034567", name="Arjun")

# After taking action
await record_agent_action_tool(action="ASKED_FOR_QR_CODE")

# When moving to next step
await transition_flow_step_tool(new_step="PROCESSING")
```

### 2. Use Mode Classifier First
```python
# Before intent classification
mode_result = await classify_and_update_mode_tool(user_input)
if mode_result["should_classify_intent"]:
    # Only classify intent for problem-related modes
    await classify_customer_intent_tool(user_input)
```

### 3. Handle Confusion Gracefully
```python
# When confused
recovery = await handle_confusion_tool(reason="User input unclear")
# Use recovery["message"] to respond
# Use recovery["guidance"] for internal decision
```

### 4. Check State Before Repeating Questions
```python
# Get state to see what's already collected
state = await get_conversation_state_tool()
if state["customer_data"]["opus_id"]:
    # Already have opus_id, don't ask again
    pass
```

## Migration from Old System

### Old Way (Rigid)
```python
# 469 lines of QR_Scanning_OPTIMIZED.txt
# Hard-coded dialogue:
"Say: जी मैं समझ गयी, मैं आपकी पूरी सहायता करूंगी"
```

### New Way (Flexible)
```python
# ~100 lines of root_instruction_v2.py
# Guidelines with variation:
"Acknowledge naturally (vary these):
- जी बिल्कुल, मैं आपकी मदद करूंगी
- समझ गयी, परेशान न हों
- ठीक है, देखते हैं"
```

## Troubleshooting

### Issue: Agent not seeing state context
**Solution:** Check that `inject_context_into_instructions()` is called in `Assistant.__init__()`

### Issue: State not persisting
**Solution:** Ensure `conversation_states/` directory exists and is writable

### Issue: Agent still robotic
**Solution:** Check that you're using `root_instruction_v2.py` (not old version)

### Issue: Off-topic questions confuse agent
**Solution:** Agent should call `classify_and_update_mode_tool()` first, before intent classification

## Future Enhancements

- Redis backend for multi-instance deployments
- State analytics dashboard
- Automatic state recovery from failures
- State-based conversation resumption
- ML-based mode classification (replace regex patterns)

