# Common Rules Integration Fix

## Problem Identified

After integrating `_COMMON_RULES.txt` to be loaded with flow-specific instructions, the agent entered an infinite loop and became unresponsive. The issues were:

### 1. **Rule Duplication & Conflicts**
- `root_instruction.py` contained detailed identity verification flow
- `_COMMON_RULES.txt` also contained the same identity verification flow
- When both were loaded, the LLM received **conflicting duplicate instructions**
- This caused the agent to restart flows, ask the same questions repeatedly, and fail to progress

### 2. **Function Call Limit Exceeded**
- Log line 239: `maximum number of function calls steps reached`
- Default limit was 10 function calls per step
- Complex flows (classify intent → load instructions → identity verification → KYC check) required more calls
- Agent would hit limit and restart, creating a loop

### 3. **Observed Behavior**
```
User: "मेरा Opus ID है t c zero two..."
Agent: "मैं अभी आपकी जानकारी देख रही हूं..."
Agent: "परेशानी के लिए माफी चाहूंगी, कैसे सहायता कर सकती हूं?" [WRONG - restarting flow]

User: "मुझे points redeem कराने हैं"
Agent: "जी मैं समझ गयी..."
Agent: "Kya aap apne registered mobile number se call kar rahe hain?" [WRONG - asking again]
```

The agent was:
- Successfully calling tools (customer lookup, KYC check)
- But then resetting and asking the same questions again
- Never proceeding to the actual flow logic

## Solution Applied

### 1. **Simplified `root_instruction.py`**
**BEFORE:** 98 lines with detailed rules duplicating `_COMMON_RULES.txt`
**AFTER:** 33 lines with only high-level flow and behavior rules

**Removed from root_instruction.py:**
- Detailed identity verification steps (now only in `_COMMON_RULES.txt`)
- Pre-lookup notice rules (now only in `_COMMON_RULES.txt`)
- Complaint consent details (now only in `_COMMON_RULES.txt`)
- Closure steps (now only in `_COMMON_RULES.txt`)

**Kept in root_instruction.py:**
- Primary flow (greet → classify → acknowledge → load instructions → follow)
- Critical behavior rules (no thinking out loud, complete sentences)
- Language and formatting rules
- Opus ID handling notes

### 2. **Increased Function Call Limit**
```python
class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=root_instruction,
            max_function_calls_per_step=15,  # Increased from default 10
            tools=[...]
        )
```

**Why 15?**
Typical flow requires:
1. `classify_customer_intent` (1 call)
2. `load_instructions_for_intent` (1 call)
3. `hardcoded_context_tool` (1 call)
4. `set_caller_context_tool` (1 call)
5. `customer_lookup_tool` (1 call)
6. `kyc_status_checker_tool` (1 call)
7. `cash_transfer_history_tool` (1 call)
8. `code_history_tool` (potential)
9. `create_enquiry_tool` or `create_complaint_tool` (1 call)
10. `ensure_record_creation_tool` (1 call)

Total: ~7-10 calls per typical flow. 15 provides buffer for complex scenarios.

### 3. **Clear Separation of Concerns**

**`root_instruction.py`** (Base system prompt):
- High-level flow orchestration
- Behavioral guidelines
- Language and formatting rules

**`_COMMON_RULES.txt`** (Flow-specific, loaded dynamically):
- Identity verification detailed steps
- Pre-lookup notice rules
- Tool execution guidelines
- Complaint consent
- Information delivery
- Additional support and closure

**Flow-specific files** (e.g., `Unable_to_redeem_points_OPTIMIZED.txt`):
- Actual business logic
- Status code handling
- Point calculations
- Specific responses

## How It Works Now

1. **Agent starts** with `root_instruction` (33 lines, high-level)
2. **User states issue** → Agent classifies intent
3. **Agent calls** `load_instructions_for_intent` → Gets `_COMMON_RULES.txt` + flow-specific file (e.g., 2500+ tokens total)
4. **Agent follows** the loaded instructions with common rules prepended
5. **Function call limit** of 15 ensures complex flows complete without hitting limit

## Token Comparison

**Before duplication removal:**
- Root: ~2383 tokens
- Common Rules: ~929 tokens (included in loaded instructions)
- Flow-specific: ~1500 tokens
- **Total per request: ~2383 tokens** (but with conflicting rules)

**After fix:**
- Root: ~800 tokens (simplified)
- Common Rules + Flow: ~2500 tokens (loaded dynamically, no conflicts)
- **Total per request: ~3300 tokens** (clean, no conflicts)

## Testing Checklist

- [ ] Agent doesn't restart flow after identity verification
- [ ] Agent doesn't ask "Kya aap registered mobile number se call kar rahe hain?" twice
- [ ] Agent successfully completes tool calls without hitting limit
- [ ] Agent follows flow-specific logic after identity verification
- [ ] "परेशानी के लिए माफी चाहूंगी" only appears when genuinely unclear, not as restart
- [ ] All flows work: KYC, Point Redemption, QR Scanning, Account Blocked

## Files Modified

1. `src/constants/root_instruction.py` - Simplified from 98 to 33 lines
2. `src/agent.py` - Added `max_function_calls_per_step=15`
3. `src/tools/instruction_loader.py` - Already correctly prepends `_COMMON_RULES.txt` (no changes needed)

