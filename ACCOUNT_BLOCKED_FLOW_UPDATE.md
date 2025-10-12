# Account Blocked Flow - Updated Documentation

## Overview
Updated `data/Instructions/Account_Blocked_OPTIMIZED.txt` to properly integrate with the `account_block_status_tool` and follow the correct conversation flow patterns.

## Key Improvements

### 1. **Proper Tool Integration**
- **Step 2** now correctly calls `account_block_status_tool(opus_id)` after identity verification
- Tool returns comprehensive block status information:
  - Block status: U (Unblocked), A (Automatic), M (Manual), P (Permanent)
  - Block reason: O (OTP), S (Scans)
  - Timeline information: hours since block, expected unblock date
  - Recommendation: none, wait, or complaint
  - Advice array with actionable next steps

### 2. **Status-Specific Response Flows**

#### **Unblocked (U)**
- Informs user account is not blocked
- Suggests alternative troubleshooting (app restart, password reset)
- Creates enquiry silently (never announced)

#### **Automatic Block (A)**
Two sub-scenarios:

**A1. Within 48 Hours:**
- Explains reason (OTP abuse or suspicious scans)
- Provides expected unblock date
- Gives guidance for future (scan practices for S, OTP practices for O)
- Creates enquiry silently (timeline guidance)

**A2. Over 48 Hours:**
- Explains the block exceeded normal auto-unblock period
- **Asks for consent** before creating complaint
- Creates complaint with 7-day timeline if user agrees
- Announces complaint number and SMS confirmation

#### **Manual Block (M)**
- Explains backend team manually blocked the account
- Informs it requires TSM/territory decision to unblock
- **Asks for consent** before creating complaint
- Advises to contact TSM via dealer for faster resolution
- Creates complaint with 7-day timeline if user agrees

#### **Permanent Block (P)**
- Apologetically explains permanent block status
- Mentions it's usually due to multiple violations
- **Asks for consent** before creating complaint
- Creates complaint with 7-day timeline if user agrees
- Announces complaint number and SMS confirmation

#### **Unknown/Error**
- Apologizes for technical issue
- **Asks for consent** before creating complaint
- Treats as investigation case

### 3. **Complaint vs Enquiry Handling**

**Enquiries (Silent):**
- Used for: status checks, timeline guidance, educational interactions
- Created automatically without consent
- NEVER announced to user
- Created via `create_record_from_account_block` tool

**Complaints (Announced):**
- Used for: investigation needed, manual/permanent blocks, 48+ hour auto-blocks
- Requires user consent ("क्या मैं आपके लिए complaint raise कर दूं?")
- ALWAYS announced with complaint number
- Includes 7-day resolution timeline
- Mentions SMS confirmation
- Created via `create_complaint_tool` after `create_record_from_account_block` proposes it

### 4. **Tool Execution Pattern**

```
1. Identity Verification
   ├─> Say pre-lookup notice ONCE
   ├─> Run identity tools SILENTLY
   └─> Extract opus_id, customer_name

2. Check Block Status
   └─> account_block_status_tool(opus_id) - SILENT

3. Parse Response & Act
   ├─> Determine block status (U/A/M/P)
   ├─> Check advice array
   ├─> Provide ONE consolidated Hindi response
   └─> If complaint needed:
       ├─> Ask consent
       ├─> create_record_from_account_block() - SILENT (gets proposal)
       ├─> create_complaint_tool() - if user agrees
       └─> Announce complaint number + timeline

4. Additional Support & Closure
```

### 5. **Response Guidelines**

**Language:**
- Mix Hindi/English naturally
- Devanagari for Hindi (never Latin script)
- "Contractor" and "Painter" never translated
- Vary phrases, avoid repetition

**Structure:**
- ONE consolidated response after all tools execute
- Include: diagnosis + reason + timeline + action + next steps
- Never mention tool names or technical details to user
- Use natural language ("मैं check कर रही हूं" not "running tool")

**Timing Information:**
- Auto-blocks: mention expected unblock date
- Manual blocks: mention block date
- Complaints: always mention 7-day resolution timeline
- Provide hours/days remaining for auto-blocks

### 6. **Consent Flow**

Before creating ANY complaint:
```
"क्या मैं आपके लिए complaint raise कर दूं?"
```

**If YES:**
```
"जी, मैंने आपकी complaint raise कर दी है। 
आपका complaint number है [number]। 
यह 7 दिन में resolve हो जाएगा। 
आपको SMS confirmation भी मिलेगा।"
```

**If NO:**
```
"ठीक है। अगर आपको बाद में complaint raise करनी हो 
तो आप हमें फिर से contact कर सकते हैं।"
```

### 7. **Educational Guidance**

**For Scan-related blocks (S):**
```
आगे चलके इन बातों का ध्यान रखें:
- Contractor को 12-digit L code scan करना है (outside bag में)
- Painter को 13-digit C code scan करना है (inside packet में)
- एक code को सिर्फ एक बार scan करें
- proper lighting में scan करें
```

**For OTP-related blocks (O):**
```
आगे चलके unnecessary OTP requests avoid करें।
```

### 8. **TSM Guidance**

For Manual blocks, always mention:
```
आप अपने नज़दीकी dealer से TSM का number लेकर 
उनसे भी situation explain कर सकते हैं।
```

## Tool Integration Summary

### Tools Used in Flow:

1. **account_block_status_tool**
   - When: After identity verification (Step 2)
   - How: Silent execution
   - Returns: Complete block status analysis

2. **create_record_from_account_block**
   - When: After explaining status to user (Step 3)
   - How: Silent execution
   - Returns: Enquiry created OR complaint proposal
   - Note: Enquiries auto-created, complaints only proposed

3. **create_complaint_tool**
   - When: After user consent (if complaint needed)
   - How: Called with proposal from step 2
   - Returns: Complaint number, timeline, SMS confirmation
   - Note: ALWAYS announce to user

## File Structure

The updated flow document includes:
- Clear step-by-step process
- Visual separators for readability
- Code-like syntax for conditional logic
- Hindi response templates with placeholders
- Comprehensive notes section
- Integration with existing _COMMON_RULES.txt

## Alignment with Existing System

✅ Follows _COMMON_RULES.txt identity verification flow
✅ Uses pre-lookup notice pattern correctly
✅ Silent tool execution with consolidated responses
✅ Proper consent flow for complaints
✅ Enquiries never announced (internal only)
✅ Complaints always announced with timeline
✅ Proper closure pattern
✅ Language mixing guidelines followed

## Testing Scenarios

The updated flow handles:
1. ✅ Account not blocked (false alarm)
2. ✅ Auto-block within 48 hours (wait guidance)
3. ✅ Auto-block over 48 hours (complaint)
4. ✅ Manual block (complaint + TSM guidance)
5. ✅ Permanent block (complaint + investigation)
6. ✅ Unknown status (complaint + investigation)
7. ✅ OTP-related blocks (guidance provided)
8. ✅ Scan-related blocks (guidance provided)
9. ✅ User declines complaint (graceful handling)
10. ✅ Tool errors (fallback to complaint)

---

**Status:** ✅ Complete
**File:** `data/Instructions/Account_Blocked_OPTIMIZED.txt`
**Date:** October 12, 2025

