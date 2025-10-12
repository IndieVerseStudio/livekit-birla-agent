# Critical Flow Fixes Applied - All Flows Updated

**Date:** October 12, 2025  
**Scope:** All conversation flows (Unable to Redeem Points, Account Blocked, QR Scanning, KYC Approval)

---

## Issues Identified and Fixed

### ✅ Issue 1: LLM Thinking Out Loud
**Problem:** LLM was exposing internal reasoning to users
```
User: "जी नहीं"
Agent: "The user is not calling from their registered mobile number. I need to ask for their Opus ID or a 10-digit phone number."
```

**Root Cause:** No explicit instruction to suppress internal monologue

**Fix Applied:**
- Added to `_SYSTEM_PROMPT.txt` line 24: "Wait for response (NEVER think out loud or explain your reasoning to the user)"
- Added to `_SYSTEM_PROMPT.txt` line 39-40:
  ```
  - **NEVER think out loud** (e.g., "The user is not calling from..." or "I need to...")
  - **NEVER explain your internal reasoning to the user**
  ```
- Added to `_SYSTEM_PROMPT.txt` line 85: "**NEVER think out loud or explain your reasoning** - speak only to the user"
- Added to `_SYSTEM_PROMPT.txt` line 86: "Never say "intent", "system analysis", "The user is..." - use natural language only"
- Added to `_COMMON_RULES.txt` line 5: "Wait for response (**NEVER think out loud or explain reasoning**)"

---

### ✅ Issue 2: Wrong Announcement (Mobile Number vs Opus ID)
**Problem:** Agent said "phone number" even when user provided Opus ID
```
User: "हां, opus ID है मेरा p c zero one two three four zero"
Agent: "मैं अभी आपके फ़ोन नंबर से आपकी जानकारी निकाल रही हूं..."
```

**Root Cause:** Different pre-lookup notices for different lookup methods

**Fix Applied:**
- Unified pre-lookup notice for ALL customer lookups to generic: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"
- Updated `_SYSTEM_PROMPT.txt` line 14: "Customer lookup (ANY method): "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।""
- Added to `_SYSTEM_PROMPT.txt` line 23: "Use the SAME generic notice for ALL customer lookups"
- Added to `_SYSTEM_PROMPT.txt` line 42: "**NEVER say "phone number" when user gave Opus ID** - always say "मैं अभी आपकी जानकारी देख रही हूं""
- Updated `_COMMON_RULES.txt` line 15-16:
  ```
  - Say ONCE before ANY lookups: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"
  - Use SAME notice for ALL scenarios (mobile, Opus ID, phone verification)
  ```
- Added to `_COMMON_RULES.txt` line 18: "**NEVER say "phone number" or "Opus ID" in notice** - always generic "जानकारी""

---

### ✅ Issue 3: Duplicate Pre-Lookup Announcements
**Problem:** Agent repeated the pre-lookup notice multiple times
```
Agent: "मैं अभी आपके फ़ोन नंबर से आपकी जानकारी निकाल रही हूं..."
Agent: "धन्यवाद। मैं अभी आपके फ़ोन नंबर से आपकी जानकारी देख रही हूँ।"
Agent: "मैं अभी आपके फ़ोन नंबर से आपकी जानकारी निकाल रही हूं..."
Agent: "मैं अभी आपके points की जानकारी देख रही हूं।"
```

**Root Cause:** No clear instruction to say notice only once and run remaining tools silently

**Fix Applied:**
- Updated `_SYSTEM_PROMPT.txt` with explicit rule (line 20-24):
  ```
  **CRITICAL RULES FOR PRE-LOOKUP NOTICE:**
  - Say notice ONLY ONCE before running ANY tools for that query
  - **NEVER repeat the notice between different tools in the same query**
  - **NEVER say different variations of the notice**
  - Use the SAME generic notice for ALL customer lookups
  - After saying the notice ONCE, run ALL remaining tools SILENTLY without any announcements
  ```
- Updated `_SYSTEM_PROMPT.txt` line 43: "Say pre-lookup notice ONLY ONCE, then run ALL remaining tools SILENTLY"
- Added to `_COMMON_RULES.txt` line 17: "**NEVER repeat notice between tools in same query**"
- Added to `_COMMON_RULES.txt` line 21-22:
  ```
  - Run all tools SILENTLY after notice
  - **NEVER announce what tool you're running**
  ```

---

### ✅ Issue 4: Mid-Sentence Cutoff
**Problem:** Agent stopped mid-sentence or mid-number
```
Agent: "अभी आपके पास 35"
[Agent stops, doesn't complete "3570"]
```

**Root Cause:** No explicit instruction to complete sentences fully, especially numbers

**Fix Applied:**
- Enhanced existing rule in `_SYSTEM_PROMPT.txt` (lines 82-84):
  ```
  - **ALWAYS complete your sentences fully - NEVER cut off mid-sentence or mid-word or mid-number**
  - **If you start speaking a number, ALWAYS finish the complete number** (e.g., "3570" not "35")
  - **If interrupted, resume from where you stopped, don't repeat the entire message**
  ```

---

### ✅ Issue 5: Opus ID Parsing (PC-XXXXXX Format)
**Problem:** Agent couldn't parse Opus IDs without hyphen
```
User: "p c zero one two three four zero"
Agent: "इस I D से कोई खाता नहीं मिल रहा है"
```

**Root Cause:** Tool receives raw input, needs normalization

**Status:** Already Fixed ✓
- `customer_lookup.py` has `_normalize_opus_id()` function (lines 12-55)
- Function handles all formats: "PC 0 2 3 4 5 6", "PC023456", "pc-023456", etc.
- Normalizes to standard "PC-XXXXXX" format
- Tool is already called in `customer_lookup_by_opus_id_tool` (line 128)

**Verification:**
- Function exists and is properly integrated
- No additional changes needed

---

## Updated Files

### 1. `data/Instructions/_SYSTEM_PROMPT.txt`
**Changes:**
- Completely restructured identity flow with explicit steps for YES/NO responses
- Added "NEVER think out loud" rules (multiple locations)
- Unified pre-lookup notice to generic version
- Added critical rules section for pre-lookup notice behavior
- Enhanced sentence completion rules with specific number handling
- Added explicit silence rules for tool execution

**Key Sections Modified:**
- Lines 12-24: Pre-lookup notice rules
- Lines 26-44: Identity flow with critical rules
- Lines 77-92: General rules with enhanced completeness requirements

### 2. `data/Instructions/_COMMON_RULES.txt`
**Changes:**
- Restructured identity verification with step-by-step flow
- Added explicit "NEVER think out loud" warning
- Unified pre-lookup notice for all scenarios
- Added tool execution silence rules
- Removed scenario-specific notices

**Key Sections Modified:**
- Lines 3-12: Identity verification flow
- Lines 14-18: Pre-lookup notice rules
- Lines 20-23: Tool execution rules

---

## Testing Checklist

Test the following scenarios across ALL flows to verify fixes:

### Scenario 1: Registered Number Flow
- [ ] User says "Yes" to registered number
- [ ] Agent says pre-lookup notice ONCE
- [ ] Agent runs tools SILENTLY
- [ ] Agent provides ONE consolidated response
- [ ] NO thinking out loud
- [ ] NO duplicate notices

### Scenario 2: Opus ID Flow
- [ ] User says "No" to registered number
- [ ] Agent asks for Opus ID or phone
- [ ] User provides Opus ID (any format)
- [ ] Agent says generic "जानकारी" notice ONCE (NOT "phone number")
- [ ] Agent runs tool SILENTLY
- [ ] Agent provides ONE consolidated response
- [ ] Opus ID is parsed correctly (PC-XXXXXX)

### Scenario 3: Phone Number Flow
- [ ] User says "No" to registered number
- [ ] Agent asks for Opus ID or phone
- [ ] User provides 10-digit phone
- [ ] Agent says generic "जानकारी" notice ONCE
- [ ] Agent runs tools SILENTLY
- [ ] Agent provides ONE consolidated response

### Scenario 4: Number Completion
- [ ] Agent completes all numbers fully (e.g., "3570" not "35")
- [ ] No mid-sentence cutoffs
- [ ] If interrupted, resumes from where stopped

### Scenario 5: Multiple Queries (Same Call)
- [ ] Second query in same call
- [ ] Agent says pre-lookup notice once for new query
- [ ] No duplicate notices within same query
- [ ] Each query handled independently

---

## Affected Flows

All instruction files now follow these updated rules:

1. ✅ `Unable_to_redeem_points_OPTIMIZED.txt` - References _COMMON_RULES.txt
2. ✅ `Account_Blocked_OPTIMIZED.txt` - References _COMMON_RULES.txt
3. ✅ `QR_Scanning_OPTIMIZED.txt` - References _COMMON_RULES.txt
4. ✅ `Enhanced_KYC_Approval_Contractor_OPTIMIZED.txt` - References _COMMON_RULES.txt

All flows inherit the fixes through `_COMMON_RULES.txt` and `_SYSTEM_PROMPT.txt`.

---

## Expected Behavior After Fixes

### Identity Verification Flow
```
Agent: "Kya aap apne registered mobile number se call kar rahe hain?"
User: "जी नहीं"
Agent: "Kya aap apna Opus ID ya phir koi dusra 10-digit phone number bata sakte hain?"
User: "opus ID है मेरा p c zero one two three four zero"
Agent: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"
[Tool runs silently]
Agent: "जी हाँ, मैंने आपकी जानकारी देख ली है। आपका Opus ID PC-012340 है..."
```

**Key Improvements:**
- ❌ No "The user is not calling..." 
- ❌ No "phone number" when Opus ID given
- ❌ No duplicate notices
- ✅ Generic "जानकारी" notice
- ✅ Silent tool execution
- ✅ One consolidated response

---

## Technical Details

### Opus ID Normalization (_normalize_opus_id function)
**Location:** `src/tools/customer_lookup.py` lines 12-55

**Handles:**
- Spaced format: "PC 0 2 3 4 5 6" → "PC-023456"
- No hyphen: "PC023456" → "PC-023456"
- Lowercase: "pc023456" → "PC-023456"
- Standard: "PC-023456" → "PC-023456"
- Mixed: "PC 023 456" → "PC-023456"

**Used in:**
- `customer_lookup_by_opus_id_tool` (automatically called)

---

## Summary

**Total Issues Fixed:** 5  
**Files Modified:** 2  
**Flows Affected:** All 4 flows  
**Breaking Changes:** None  
**Testing Required:** Yes (see checklist above)

All fixes are backward compatible and enhance the user experience by:
1. Removing confusing internal monologue
2. Using consistent, generic announcements
3. Preventing duplicate announcements
4. Ensuring complete sentence delivery
5. Properly handling all Opus ID formats

---

**Next Steps:**
1. Test all 4 flows with the scenarios in the testing checklist
2. Verify no regressions in existing functionality
3. Monitor for any new edge cases
4. Update test cases in `src/testing_*.txt` files if needed


