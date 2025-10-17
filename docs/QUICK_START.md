# Quick Start: State Management System

## 🚀 5-Minute Overview

### What Changed?

**Before:** Rigid scripts, robotic responses, gets confused easily  
**After:** Natural conversation, flexible responses, intelligent recovery

### Key Files

```
src/utils/conversation_state.py          # State manager
src/utils/conversation_mode_classifier.py # Mode router
src/tools/conversation_state_tools.py    # 8 tools for agent
src/constants/root_instruction_v2.py     # New lean instruction
```

---

## 🔧 Quick Setup

### 1. No Configuration Needed
The system is **already integrated** into `agent.py`. Just run your agent:

```bash
python src/agent.py dev
```

### 2. State Files Location
```
conversation_states/
├── state_<room_name>.json       # Active conversations
└── state_<room_name>.json.archived  # Completed conversations
```

---

## 🎯 8 New Tools for Agent

### 1. `classify_and_update_mode_tool(user_input)`
**When:** First thing on every user turn  
**Returns:** Mode (GREETING, PROBLEM_SOLVING, OFF_TOPIC, etc.)  
**Example:**
```python
mode_result = await classify_and_update_mode_tool("QR code scan nahi ho raha")
# Returns: {"mode": "PROBLEM_STATEMENT", "should_classify_intent": true}
```

### 2. `update_customer_data_tool(opus_id, name, user_type)`
**When:** After successful customer lookup  
**Example:**
```python
await update_customer_data_tool(
    opus_id="PC-034567",
    name="Arjun Singh",
    user_type="CONTRACTOR"
)
```

### 3. `transition_flow_step_tool(new_step)`
**When:** Moving to next step in flow  
**Example:**
```python
await transition_flow_step_tool("CODE_COLLECTION")
```

### 4. `record_agent_action_tool(action)`
**When:** After taking significant action  
**Example:**
```python
await record_agent_action_tool("ASKED_FOR_QR_CODE")
```

### 5. **`handle_confusion_tool(reason)` ⭐**
**When:** Confused or uncertain  
**Returns:** Recovery strategy + Hindi message  
**Example:**
```python
recovery = await handle_confusion_tool(reason="User input unclear")
# Use recovery["message"] to respond
# Example: "क्षमा कीजिए, कृपया अपनी बात फिर से बताइए?"
```

### 6. `get_conversation_state_tool()`
**When:** Need detailed state info  
**Returns:** Full state dictionary  

### 7. `update_conversation_mode_tool(new_mode)`
**When:** Manually changing mode  
**Example:**
```python
await update_conversation_mode_tool("CLOSING")
```

### 8. `reset_error_recovery_tool()`
**When:** Conversation back on track  
**Example:**
```python
await reset_error_recovery_tool()
```

---

## 🎭 8 Conversation Modes

| Mode | When | Agent Behavior |
|------|------|----------------|
| **GREETING** | "Namaste", "Hello" | Greet warmly, offer help |
| **PROBLEM_STATEMENT** | "QR code nahi ho raha" | Listen, classify intent |
| **PROBLEM_SOLVING** | Mid-conversation | Follow flow for intent |
| **ANSWERING_QUESTION** | "Haan", "Nahi" | Process answer, next step |
| **PROVIDING_DATA** | "PC-034567" | Confirm, validate, lookup |
| **CLARIFICATION** | "Matlab kya hai?" | Explain clearly, resume |
| **OFF_TOPIC** | "Mausam kaisa hai?" | Acknowledge, redirect |
| **CLOSING** | "Thank you, bye" | Thank warmly, close |

---

## 💬 Response Variation Examples

### Old Way (Rigid):
```
"Say: जी मैं समझ गयी, मैं आपकी पूरी सहायता करूंगी"
```

### New Way (Flexible):
```
Acknowledge naturally (agent picks variation):
- "जी बिल्कुल, मैं आपकी मदद करूंगी"
- "समझ गयी, परेशान न हों"
- "ठीक है, देखते हैं कैसे help कर सकते हैं"
- "हां, यह problem मैं solve कर सकती हूं"
```

---

## 🔄 Typical Conversation Flow

### Turn 1: Greeting
```
User: "Namaste"
Agent: classify_and_update_mode_tool() → GREETING
Agent: "Namaste! Birla Opus में आपका स्वागत है..."
```

### Turn 2: Problem Statement
```
User: "QR code scan nahi ho raha"
Agent: classify_and_update_mode_tool() → PROBLEM_STATEMENT
Agent: classify_customer_intent_tool() → QR_SCANNING
Agent: update_conversation_mode_tool("PROBLEM_SOLVING")
Agent: "जी बिल्कुल, मैं मदद करूंगी..."
```

### Turn 3: Identity Verification
```
User: "Haan, mere registered number se"
Agent: classify_and_update_mode_tool() → ANSWERING_QUESTION
Agent: customer_lookup_tool()
Agent: update_customer_data_tool()
Agent: "आपका naam Arjun Singh hai?"
```

### Turn 4: Off-Topic (NEW)
```
User: "Waise aaj mausam kaisa hai?"
Agent: classify_and_update_mode_tool() → OFF_TOPIC
Agent: "अच्छा! वैसे मैं customer service के लिए हूं..."
Agent: update_conversation_mode_tool("PROBLEM_SOLVING")
Agent: "QR code ki problem solve karte hain?"
```

### Turn 5: Confusion Recovery (NEW)
```
User: [Something unclear]
Agent: handle_confusion_tool(reason="Unclear input")
Agent: "क्षमा कीजिए, कृपया अपनी बात फिर से बताइए?"
```

---

## 🎨 Creating Compact Flow Instructions

### Template:
```
**[INTENT] FLOW (Compact Version)**

**STEP 1: [NAME]**
Brief description
Tool calls: tool_name(params)
Decision logic

**STEP 2: [NAME]**
Brief description
If-then logic
Tool calls

...

**CLOSURE:**
Announcement format
Closing phrase
```

### Example (QR Scanning):
```
**QR SCANNING FLOW**

**STEP 1: IDENTITY**
Follow _COMMON_RULES.txt
Call: update_customer_data_tool()
Transition: transition_flow_step_tool("CODE_COLLECTION")

**STEP 2: CHECK HISTORY**
Say: "Recent scan history dekh rahi hun"
Call: code_history_tool(caller_opus_pc_id, user_type, limit=1)
If found → Verify product → Use history
If not found → Collect manually

...
```

---

## 🐛 Common Issues

### Issue: Agent repeats same phrase
**Solution:** Using old root_instruction. Switch to `root_instruction_v2.py`

### Issue: Agent confused by off-topic
**Solution:** Call `classify_and_update_mode_tool()` first, before intent classification

### Issue: Agent stays silent when stuck
**Solution:** Ensure `handle_confusion_tool` is registered and agent knows to call it

### Issue: State not persisting
**Solution:** Check `conversation_states/` directory exists and is writable

---

## 📊 State Structure

```json
{
  "session_id": "room_123",
  "conversation_mode": "PROBLEM_SOLVING",
  "current_intent": "QR_SCANNING",
  "flow_state": {
    "step": "CODE_COLLECTION",
    "completed_steps": ["GREETING", "IDENTITY_VERIFICATION"]
  },
  "customer_data": {
    "opus_id": "PC-034567",
    "name": "Arjun Singh",
    "user_type": "CONTRACTOR"
  },
  "last_agent_action": "ASKED_FOR_QR_CODE",
  "turn_count": 5,
  "error_recovery": {
    "confusion_count": 0,
    "empty_response_count": 0
  }
}
```

---

## 🎯 Best Practices

### 1. Always Classify Mode First
```python
# ✅ CORRECT
mode = await classify_and_update_mode_tool(user_input)
if mode["should_classify_intent"]:
    intent = await classify_customer_intent_tool(user_input)

# ❌ WRONG
intent = await classify_customer_intent_tool(user_input)  # Skips mode check
```

### 2. Update State After Data Collection
```python
# ✅ CORRECT
result = await customer_lookup_tool()
await update_customer_data_tool(opus_id=result["opus_id"], name=result["name"])

# ❌ WRONG
result = await customer_lookup_tool()
# State not updated - will forget data
```

### 3. Use Confusion Tool When Stuck
```python
# ✅ CORRECT
if unclear_input:
    recovery = await handle_confusion_tool(reason="Unclear input")
    # Respond with recovery["message"]

# ❌ WRONG
if unclear_input:
    # Stay silent or give generic error
```

### 4. Record Actions for Context
```python
# ✅ CORRECT
await record_agent_action_tool("ASKED_FOR_QR_CODE")
# Now state knows last action

# ❌ WRONG
# Don't record actions - loses context
```

---

## 🚦 Decision Tree

```
User Input
    ↓
classify_and_update_mode_tool()
    ↓
    ├─ GREETING → Greet warmly
    ├─ PROBLEM_STATEMENT → classify_customer_intent_tool()
    ├─ PROBLEM_SOLVING → Continue flow
    ├─ ANSWERING_QUESTION → Process answer
    ├─ PROVIDING_DATA → Validate & lookup
    ├─ CLARIFICATION → Explain & resume
    ├─ OFF_TOPIC → Redirect
    └─ CLOSING → Thank & close
```

---

## 📚 Learn More

- **Full Guide:** `docs/STATE_MANAGEMENT_GUIDE.md`
- **Implementation Details:** `docs/PHASE_1_IMPLEMENTATION.md`
- **Test Examples:** `src/test_state_management.py`
- **Compact Flow Example:** `data/Instructions/QR_Scanning_COMPACT.txt`

---

## ✅ Checklist for New Flows

When creating a new compact flow instruction:

- [ ] Remove rigid scripts, use guidelines
- [ ] Add response variation examples
- [ ] Integrate state tool calls
- [ ] Reference _COMMON_RULES.txt instead of repeating
- [ ] Target 50-100 lines (vs 400+ in optimized)
- [ ] Use natural language descriptions
- [ ] Include tool call examples
- [ ] Add status handling guidelines
- [ ] Test with real conversations

---

**You're Ready!** 🎉

The system is fully implemented and integrated. Just run your agent and see the dramatic improvement in natural conversation, error recovery, and flexibility!

