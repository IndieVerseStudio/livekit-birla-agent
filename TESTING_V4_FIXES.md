# 🧪 Testing V4 Critical Fixes

## What Was Fixed

### Issue 1: Bloated Root Instruction ✅
**Before:** 263 lines with identity verification embedded
**After:** ~80 lines, identity as separate flow

### Issue 2: No Input Confirmation ✅
**Before:** Bot called tools immediately
**After:** Bot repeats back and waits for confirmation

### Issue 3: Bot Hangs After Name Confirmation ✅
**Before:** Bot updates state then stops
**After:** Bot updates state, then loads intent flow

---

## Test Cases

### 🔍 Test 1: New User with QR Issue

**Expected Flow:**
```
Agent: "Namaste! Kaise madad kar sakti hun?"
User: "QR code scan nahi ho raha"

[Bot classifies intent → QR_SCANNING]
[Bot checks prerequisites → incomplete]
[Bot loads IDENTITY_VERIFICATION flow]

Agent: "Kya aap registered number se call kar rahe hain?"
User: "Nahi"
Agent: "Theek hai. Opus ID ya phone number bata sakte hain?"
User: "p c zero one two three four five"

[CRITICAL: Bot should repeat back!]
Agent: "Toh aapka Opus ID hai P C 0 1 2 3 4 5. Sahi hai?"
User: "Haan"

Agent: "Main aapki jaankari dekh rahi hun"
[Calls customer_lookup_by_opus_id_tool]

Agent: "Kya aapka naam Aarav Sharma hai?"
User: "Haan"

[CRITICAL: Bot should NOT hang here!]
Agent: "Bahut accha!"
[Calls update_customer_data_tool]
Agent: "Theek hai, toh ab hum aapki QR code ki problem solve karte hain"
[Loads QR_Scanning flow]

Agent: "Main aapki recent scan history dekh rahi hun"
[Continues with QR flow]
```

**What to Watch in Logs:**
```bash
# Should see these tool calls in order:
1. classify_customer_intent_tool
2. check_prerequisites_tool (returns all_complete=False)
3. load_instructions_for_intent("IDENTITY_VERIFICATION")
4. [After confirmation] customer_lookup_by_opus_id_tool
5. [After name confirmed] update_customer_data_tool
6. load_instructions_for_intent("QR_SCANNING")  ← MUST HAPPEN!
7. code_history_tool (from QR flow)
```

**Pass Criteria:**
- ✅ Bot repeats Opus ID back before lookup
- ✅ Bot waits for user confirmation
- ✅ Bot asks for name confirmation
- ✅ Bot does NOT hang after name confirmed
- ✅ Bot proceeds to QR flow

**Fail Signs:**
- ❌ Bot calls customer_lookup immediately without repeating back
- ❌ Bot stays silent after name confirmation
- ❌ No load_instructions_for_intent("QR_SCANNING") in logs

---

### 🔍 Test 2: User Corrects Input

**Expected Flow:**
```
Agent: "Opus ID bata sakte hain?"
User: "p c one two three four five"

Agent: "Toh aapka Opus ID hai P C 1 2 3 4 5. Sahi hai?"
User: "Nahi, p c ZERO one two three four five"

[Bot should ask again or correct]
Agent: "Achha, toh P C 0 1 2 3 4 5. Ab sahi hai?"
User: "Haan sahi hai"

Agent: "Main jaankari dekh rahi hun"
[Now calls tool with correct ID]
```

**Pass Criteria:**
- ✅ Bot accepts correction
- ✅ Bot repeats corrected version
- ✅ Bot uses corrected version in tool call

**Fail Signs:**
- ❌ Bot ignores correction
- ❌ Bot calls tool with wrong ID

---

### 🔍 Test 3: Phone Number Input

**Expected Flow:**
```
Agent: "Opus ID ya phone bata sakte hain?"
User: "Mobile number hai, 9 8 1 2 3 4 5 6 7 2"

Agent: "Toh aapka mobile number hai 9 8 1 2 3 4 5 6 7 2. Sahi hai?"
User: "Haan"

Agent: "Main jaankari dekh rahi hun"
[Calls verify_phone_number tool]
```

**Pass Criteria:**
- ✅ Bot repeats phone number with spaces
- ✅ Bot waits for confirmation
- ✅ Bot calls verify_phone_number with correct number

---

### 🔍 Test 4: Returning User (Prerequisites Already Done)

**Expected Flow:**
```
[State already has: opus_id, name, user_type, phone]

Agent: "Namaste! Kaise madad kar sakti hun?"
User: "KYC approval ka status chahiye"

[Bot classifies intent → KYC_APPROVAL]
[Bot checks prerequisites → complete!]
[Bot loads KYC flow directly]

Agent: "Main aapki KYC status dekh rahi hun"
[Goes straight to KYC flow, NO identity verification!]
```

**What to Watch in Logs:**
```bash
# Should see:
1. classify_customer_intent_tool
2. check_prerequisites_tool (returns all_complete=True)
3. load_instructions_for_intent("KYC_APPROVAL")  ← Direct!
4. [KYC flow tools]

# Should NOT see:
❌ load_instructions_for_intent("IDENTITY_VERIFICATION")
```

**Pass Criteria:**
- ✅ Bot skips identity verification
- ✅ Bot goes straight to KYC flow
- ✅ No questions about Opus ID/name

---

### 🔍 Test 5: Registered Number Flow

**Expected Flow:**
```
Agent: "Kya aap registered number se call kar rahe hain?"
User: "Haan"

Agent: "Main aapki jaankari dekh rahi hun"
[Calls hardcoded_context_tool, set_caller_context_tool, customer_lookup_tool]

Agent: "Kya aapka naam [NAME] hai?"
User: "Haan"

[Bot should proceed to intent flow]
Agent: "Bahut accha! Toh ab hum [problem] solve karte hain"
[Loads intent flow]
```

**Pass Criteria:**
- ✅ Bot skips asking for Opus ID/phone
- ✅ Bot still verifies name
- ✅ Bot proceeds to intent flow after name confirmation

---

## Logs to Check

### Good Pattern (V4 Fixed):
```
INFO - executing tool: classify_customer_intent_tool
INFO - executing tool: check_prerequisites_tool
INFO - executing tool: load_instructions_for_intent IDENTITY_VERIFICATION
[User provides Opus ID]
LLM response: "Toh aapka Opus ID hai P C..."  ← Repeating back!
[User confirms]
INFO - executing tool: customer_lookup_by_opus_id_tool
LLM response: "Kya aapka naam..."
[User confirms name]
INFO - executing tool: update_customer_data_tool
INFO - executing tool: load_instructions_for_intent QR_SCANNING  ← MUST BE HERE!
INFO - executing tool: code_history_tool  ← QR flow started
```

### Bad Pattern (Issue 3 - Old V3):
```
INFO - executing tool: update_customer_data_tool
[Then nothing! Bot hangs]
❌ No load_instructions_for_intent after name confirmation
```

---

## Quick Test Commands

### Start Agent:
```bash
uv run agent.py dev
```

### Watch for these in logs:
```bash
# Issue 1 (Fixed): Root instruction size
# Should see root_instruction_v4 imported (not v3)

# Issue 2 (Fixed): Input confirmation
# Look for LLM response repeating Opus ID/phone

# Issue 3 (Fixed): Name confirmation hang
# After update_customer_data_tool, MUST see load_instructions_for_intent
```

---

## Success Metrics

### Conversation should be:
1. **Smooth:** No hanging/silence after name confirmation
2. **Safe:** Always confirm input before lookup
3. **Efficient:** Returning users skip identity verification

### Logs should show:
1. **Lean root:** v4 imported (not v3)
2. **Confirmations:** Bot repeats back inputs
3. **Transitions:** load_instructions_for_intent after prerequisites complete

---

## If Tests Fail

### Issue: Bot not repeating Opus ID back
**Check:** Is IDENTITY_VERIFICATION_FLOW.txt loaded?
**Fix:** Ensure intent_to_file_compact has IDENTITY_VERIFICATION mapping

### Issue: Bot still hangs after name confirmation
**Check:** Logs after update_customer_data_tool
**Fix:** Ensure IDENTITY_VERIFICATION_FLOW.txt has explicit load_instructions_for_intent call

### Issue: Bot still asks for identity when returning
**Check:** check_prerequisites_tool return value
**Fix:** Ensure state has opus_id, name, user_type, phone populated

---

## Version Summary

**V1-V2:** Basic state management, compact flows
**V3:** LLM-driven intelligence, prerequisite system
**V4 (Current):** 
- ✅ Ultra-lean root (identity separate)
- ✅ Input confirmation mandatory
- ✅ Explicit transitions (no hanging)

**Files changed in V4:**
- `root_instruction_v4.py` (NEW)
- `IDENTITY_VERIFICATION_FLOW.txt` (NEW)
- `instruction_loader.py` (updated mapping)
- `agent.py` (uses v4)

**Ready to test!** 🚀

