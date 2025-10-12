# Additional Fixes - Unable to Redeem Points Flow

**Date:** October 12, 2025  
**Test Case:** PC-069270 (Meera Kulkarni)

---

## Issues Found in Latest Test Run

### Issue 1: Still Saying "Phone Number" ❌
**Problem:**
```
Agent: "मैं अभी आपके फ़ोन नंबर से आपकी जानकारी निकाल रही हूं..."
```
Even though user provided Opus ID.

**Root Cause:**
- LLM prompt cache not updating with new rules
- Not explicit enough about FORBIDDEN phrases

**Fix Applied:**
Updated `_SYSTEM_PROMPT.txt` with explicit FORBIDDEN PHRASES list:
```
**FORBIDDEN PHRASES - NEVER SAY:**
  * "मैं अभी आपके फ़ोन नंबर से..." (WRONG - too specific)
  * "मैं अभी आपके mobile number से..." (WRONG - too specific)  
  * "मैं अभी आपके Opus ID से..." (WRONG - too specific)
- **ONLY SAY**: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।" (CORRECT - generic)
```

---

### Issue 2: Wrong Point Threshold for Repeat Users ✅ FIXED
**Problem:**
`Unable_to_redeem_points_OPTIMIZED.txt` Step 4B said:
```
Check if points >= 5000  // WRONG for repeat users!
```

**Correct Behavior:**
- First time: Need >= 5000 points
- Repeat users: Need >= 500 points

**Fix Applied:**
Updated `Unable_to_redeem_points_OPTIMIZED.txt` line 32-38:
```
**STEP 4B: NOT FIRST TIME REDEMPTION**
Check if points >= 500:  // CORRECT!
- **If points < 500 (NO)**:
  * Inform: "Redemption ke liye minimum 500 points chahiye..."
```

---

### Issue 3: Test Case Data Mismatch ✅ FIXED
**Problem:**
Test case 2.1 expected Status=N, but actual data shows Status=Y

**Data Analysis for PC-069270:**
```csv
TXN-842754713240, Status=Y, updated_at=08/09/25  ← MOST RECENT!
TXN-297250222670, Status=R, updated_at=02/09/25
TXN-320862104907, Status=N, updated_at=16/04/25
```

Cash transfer tool sorts by `updated_at` (descending), so returns Status=Y.

**Fix Applied:**
Updated test case to match actual data:
```
# Test Case 2.1: Repeat user, sufficient points, Status Y (TRANSFER_SUCCESS)
Meera Kulkarni | 9812345699 | PC-069270 | Has Y transfers, ~8600 points, latest status=Y
Expected: "Transfer successful ho gaya hai. Sahi bank account check kar rahe hain ye confirm kijiye"
Action: Create Enquiry (Subject: Transfer successful - verify bank account)
```

---

## Expected Behavior After Fixes

### Correct Flow for PC-069270 (Meera Kulkarni):

```
User: "Points redeem नहीं हो रहा है"
Agent: "Kya aap apne registered mobile number se call kar rahe hain?"
User: "जी नहीं"
Agent: "Kya aap apna Opus ID ya fir dusra mobile number bata sakte hain?"
User: "PC zero six nine two seven zero"
Agent: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"
[Tools run silently: customer_lookup_by_opus_id → cash_transfer_history]
Agent: "मीरा जी, आपके पास 8609 points हैं। आपका पिछला transfer successful हो गया था। 
       कृपया सही bank account check कर रहे हैं ye confirm kijiye।"
```

**Key Points:**
- ✅ Says generic "जानकारी" NOT "फ़ोन नंबर"
- ✅ Says notice ONCE
- ✅ Runs tools silently
- ✅ Reports correct status (Y = Success)
- ✅ Uses correct threshold (500 for repeat, not 5000)

---

## Files Modified

1. **`data/Instructions/_SYSTEM_PROMPT.txt`**
   - Added explicit FORBIDDEN PHRASES list (lines 47-51)
   - Made pre-lookup notice requirement crystal clear

2. **`data/Instructions/Unable_to_redeem_points_OPTIMIZED.txt`**
   - Fixed Step 4B threshold: 5000 → 500 (line 32)
   - Fixed enquiry subject to match (line 35)

3. **`src/testing_unable_to_redeem_points.txt`**
   - Updated Test Case 2.1 to match actual data (lines 35-39)
   - Changed from Status=N to Status=Y expectation

---

## Testing Instructions

### Clear LLM Cache:
The agent may have cached the old system prompt. To ensure fresh behavior:
1. Restart the agent: `Ctrl+C` then `uv run agent.py dev`
2. Start new conversation (new room)
3. Test with PC-069270

### Test Scenarios:

**Scenario 1: Opus ID Format (Should Work)**
```
User: "PC zero six nine two seven zero"
Agent: Should normalize to "PC-069270" ✓
```

**Scenario 2: Generic Notice (Should Work)**
```
Agent: Must say "मैं अभी आपकी जानकारी देख रही हूं" 
Agent: Must NOT say "मैं अभी आपके फ़ोन नंबर से..." ✓
```

**Scenario 3: Correct Status (Should Work)**
```
PC-069270 → Status Y (Success)
Expected: "Transfer successful ho gaya था" ✓
```

**Scenario 4: Correct Threshold (Should Work)**
```
Repeat user with 600 points → Should PASS (≥500) ✓
Repeat user with 400 points → Should FAIL (<500) ✓
```

---

## Additional Test Cases for Status N

If you want to test Status=N (TRANSFER_FAILED), use these Opus IDs instead:

### PC-047058 (Riya Saxena):
```
Latest: TXN-282962573406, Status=N, updated_at=07/08/25
Expected: "Account block ho gaya hai ya verify nahi hua hai"
```

### PC-090123 (Siddharth Jain):
```
Latest: TXN-540305332309, Status=N
Expected: "Account block ho gaya hai ya verify nahi hua hai"
```

---

## Summary

**Issues Fixed:** 3
- ✅ Wrong threshold for repeat redemption (5000 → 500)
- ✅ Test case mismatch (updated to reflect actual data)
- ⚠️ Generic notice enforcement (strengthened with FORBIDDEN list, needs cache clear)

**Next Steps:**
1. Restart agent to clear LLM prompt cache
2. Test with PC-069270 (should see Status Y / Success)
3. Test with PC-047058 or PC-090123 (should see Status N / Failed)
4. Verify no more "phone number" announcements


