# Double Announcement Fix - Account Block Flow

## Issue Identified
During testing, the AI was repeating "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।" **twice** for subsequent account block status queries in the same conversation.

### Example from User Flow:
```
Agent: मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।
मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।  ← DUPLICATE
Diya Patel, माफी चाहूंगी...
```

## Root Cause
When handling multiple account queries in the same conversation:
1. The `customer_lookup_by_opus_id_tool` or `customer_lookup_tool` was being called (triggering first announcement)
2. Then the `account_block_status_tool` was being called (triggering second announcement)
3. The LLM was announcing "checking" separately for each tool execution instead of once for both

## Solution Applied
Updated `data/Instructions/Account_Blocked_OPTIMIZED.txt` with explicit instructions:

### Changes Made:

#### 1. Added Section for Multiple Queries (after Step 1)
```
**IMPORTANT FOR MULTIPLE QUERIES IN SAME CONVERSATION:**
- If user asks about a different account/Opus ID in the same call, say the pre-lookup notice ONCE: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"
- Then run BOTH lookup and block status tools silently
- **NEVER repeat the pre-lookup notice between tools**
- Give ONE consolidated response after both tools complete
```

#### 2. Updated Step 2 Instructions
```
**STEP 2: CHECK ACCOUNT BLOCK STATUS (mandatory)**
**CRITICAL:** After identity verification, immediately run:
→ `account_block_status_tool(opus_id=opus_id)` (SILENT execution)
**DO NOT announce "checking" again - this was already announced in Step 1**
```

#### 3. Added to Important Notes Section
```
2. **Pre-Lookup Announcement:**
   - Say "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।" ONLY ONCE before running lookup and block status tools
   - **NEVER repeat this between tools** - both tools run silently after the single announcement
   - For multiple account queries in the same call, say it once per account check, not once per tool
```

## Expected Behavior After Fix

### For First Account Query:
```
Agent: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"
[Runs lookup tool SILENTLY]
[Runs account_block_status_tool SILENTLY]
Agent: "[Customer name], मुझे check करने पर पता चला है कि..."
```

### For Subsequent Account Queries in Same Call:
```
Agent: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"  ← ONCE ONLY
[Runs customer_lookup_by_opus_id_tool SILENTLY]
[Runs account_block_status_tool SILENTLY]
Agent: "[Customer name], मुझे check करने पर पता चला है कि..."
```

## Testing Recommendations
Test the following scenarios:
1. Single account block query (should work as before with one announcement)
2. Multiple account queries in same call using different Opus IDs (should have one announcement per account, not two)
3. Multiple account queries using phone numbers (should have one announcement per account, not two)
4. Mix of Opus ID and phone number queries (should have one announcement per account, not two)

## Files Modified
- `data/Instructions/Account_Blocked_OPTIMIZED.txt` - Added explicit instructions to prevent double announcements

## Related Issues
- This fix aligns with the closure flow fix where we prevented double "क्या कुछ और सहायता कर सकती हूं?" questions
- Both issues stem from the need for more explicit instructions about when to announce vs when to execute silently

