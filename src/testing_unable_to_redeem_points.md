# Testing Data for Unable to Redeem Points Flow (UPDATED)
# Format: Name | Mobile | Opus ID | KYC Status | Latest Transaction Status | Description

# DATA SOURCES:
# - mock.csv: Customer basic info (name, mobile, opus_id, kyc_status)
# - cash_transfer.csv: Transfer history with status codes (N/P/R/Y/X) - sorted by updated_at
# - point_history.csv: Point credits (C) and debits (D), balance tracking
# Cash Transfer Tool: Returns LATEST transaction (highest updated_at) + point_balance + is_first_redemption

# KYC STATUS CODES (in mock.csv):
# F = APPROVED (Fully verified - can proceed)
# P = PENDING (Awaiting approval - blocked)
# N = NOT STARTED (No KYC submitted - blocked)
# R = REJECTED (Rejected documents - blocked)

# TRANSACTION STATUS CODES (in cash_transfer.csv):
# N = TRANSFER_FAILED (Account blocked or not verified)
# P = PENDING (Bank pending, wait 24-48 hours)
# R = TRANSFER_REJECTED (Bank rejected transfer)
# Y = TRANSFER_SUCCESS (Successful transfer)
# X = TRANSFER_REVERSED (Transaction failed, points added back)

# ============================================================================
# UPDATED FLOW LOGIC:
# ============================================================================
# STEP 1: Identity verification (with confirmation for non-registered)
# STEP 2: KYC status check (silent)
#   - If KYC != F (APPROVED): Block flow, inform, create enquiry, END
#   - If KYC = F: Proceed to Step 3
# STEP 3: Get latest cash transfer (by updated_at) + point_balance + is_first_redemption
# STEP 4: Check is_first_redemption flag
# STEP 5A: If first time, check points >= 5000
# STEP 5B: If not first time, check points >= 500
# STEP 6: Check latest transaction status (N/P/R/Y/X)
# STEP 7: Provide consolidated response

# ============================================================================
# CATEGORY 1: KYC BLOCKED (Status P, N, or R)
# ============================================================================
# These users will NEVER reach point/transaction checks

# Test Case 1.1: KYC PENDING
Diya Patel | 9812345671 | PC-023456 | KYC=P | Has transactions
Expected: "Points redeem karne se pehle KYC approval hona zaroori hai"
Action: Create Enquiry (Subject: KYC needs approval before redeeming points)
Note: Flow ENDS here, never checks points or transactions

# Test Case 1.2: KYC NOT STARTED
Ishita Mishra | 9812345679 | PC-012340 | KYC=N | No transactions
Expected: "Points redeem karne se pehle KYC approval hona zaroori hai"
Action: Create Enquiry (Subject: KYC needs approval before redeeming points)
Note: Flow ENDS here

# Test Case 1.3: KYC REJECTED
Arjun Singh | 9812345672 | PC-034567 | KYC=R | Has transactions
Expected: "KYC reject ho gaya hai. Kripya documents dobara submit kijiye"
Action: Create Enquiry (Subject: KYC rejected - resubmission required)
Note: Flow ENDS here

# Test Case 1.4: KYC PENDING (with points and good history)
Gaurav Chopra | 9812345698 | PC-058169 | KYC=P | Latest=P, ~8000 points
Expected: Still blocked by KYC, never checks points
Action: Create Enquiry (KYC approval needed)
Note: Even with sufficient points, KYC blocks redemption

# ============================================================================
# CATEGORY 2: KYC APPROVED - FIRST TIME REDEMPTION - INSUFFICIENT POINTS
# ============================================================================
# Users with KYC=F, is_first_redemption=true, points < 5000

# Test Case 2.1: First-time, very low points
Aarav Sharma | 9812345670 | PC-012345 | KYC=F | Latest=Y, ~300 points
Expected: "First time redemption ke liye 5000 points chahiye. Aapke paas 300 points"
Action: Create Enquiry (Subject: Minimum 5000 points required for Redemption - Contractor)
Note: Has Y transfer but not enough points for next redemption

# Test Case 2.2: First-time, moderate points
# (Need to find user with KYC=F, no Y transfers, 1000-4999 points)
# Use Neha Gupta | 9812345673 | PC-045678 | KYC=F if points < 5000

# ============================================================================
# CATEGORY 3: KYC APPROVED - FIRST TIME REDEMPTION - SUFFICIENT POINTS
# ============================================================================
# Users with KYC=F, is_first_redemption=true, points >= 5000

# Test Case 3.1: First time, sufficient points, Status Y (SUCCESS)
Myra Chauhan | 9812345685 | PC-024680 | KYC=F | Latest=Y, 8000+ points
Cash Transfer: Check latest with status=Y
Expected: "Transfer successful ho gaya hai. Sahi bank account check kar rahe hain ye confirm kijiye"
Action: Create Enquiry (Subject: Transfer successful - verify bank account)

# Test Case 3.2: First time, sufficient points, Status P (PENDING)
# Find user with KYC=F, no prior Y, latest=P, 5000+ points
# Check Amit Chandra | 9812345769 | PC-069270 if has right status

# Test Case 3.3: First time, sufficient points, Status R (REJECTED)
# Find user with KYC=F, no prior Y, latest=R, 5000+ points
Expected: "Request bank ne reject kar diya hai"
Action: Ask consent → Create Complaint (Type: Opus ID App | Issue: Bank rejected transfer)

# ============================================================================
# CATEGORY 4: KYC APPROVED - REPEAT REDEMPTION - INSUFFICIENT POINTS
# ============================================================================
# Users with KYC=F, is_first_redemption=false, points < 500

# Test Case 4.1: Repeat user, has Y transfer, low points
Vivaan Das | 9812345680 | PC-023401 | KYC=F | Has Y, current <500
Cash Transfer: Latest TXN-277239977571 | Status=N | updated_at=30/11/24
Expected: "Minimum 500 points chahiye. Aapke paas [X] points"
Action: Create Enquiry (Subject: Minimum 500 points required for Redemption)
Note: Even though latest is N, if points < 500, that's checked first

# ============================================================================
# CATEGORY 5: KYC APPROVED - REPEAT REDEMPTION - SUFFICIENT POINTS
# ============================================================================
# Users with KYC=F, is_first_redemption=false, points >= 500

# Test Case 5.1: Repeat, sufficient points, Status N (TRANSFER_FAILED)
Vivaan Das | 9812345680 | PC-023401 | KYC=F | Latest=N, 800+ points
Cash Transfer: TXN-277239977571 | Status=N | updated_at=30/11/24 15:37
Expected: "Account block ho gaya hai ya verify nahi hua hai"
Action: Create Enquiry (Subject: Account blocked or not verified - unable to redeem)

# Test Case 5.2: Repeat, sufficient points, Status P (PENDING)
Riya Saxena | 9812345697 | PC-047058 | KYC=F | Latest=P
Cash Transfer: TXN-931053095217 | Status=P | Reason: Exceeded daily limit
Expected: "Cash transfer request bank se pending hai. 24-48 hours wait kijiye"
Action: Create Enquiry (Subject: Cash transfer pending - wait 24-48 hours)

# Test Case 5.3: Repeat, sufficient points, Status R (REJECTED)
Kabir Kumar | 9812345674 | PC-056789 | KYC=F (need to verify) | Latest=R
Cash Transfer: TXN-043205340808 | Status=R | updated_at=28/03/25 9:17
Expected: "Request bank ne reject kar diya hai"
Action: Ask consent → Create Complaint (Type: Opus ID App | Issue: Bank rejected transfer)

# Test Case 5.4: Repeat, sufficient points, Status Y (SUCCESS)
# NOTE: PC-069270 latest transaction is TXN-842754713240 | Status=Y | updated_at=08/09/25 2:44
# But KYC needs to be F for this test
# Alternative: Use Rohan Mehta | 9812345676 | PC-078901 | KYC needs check
# ACTUAL BEST: Check Ananya Reddy | 9812345677 | PC-089012 | KYC=F
Cash Transfer: Check latest Y transaction
Expected: "Transfer successful ho gaya hai. Sahi bank account check kar rahe hain ye confirm kijiye"
Action: Create Enquiry (Subject: Transfer successful - verify bank account)

# Test Case 5.5: Repeat, sufficient points, Status X (TRANSFER_REVERSED)
# Need to find user with KYC=F, has Y history, latest=X, 500+ points
Expected: "Transaction complete nahi ho payi aur points account mein wapas add kar diye"
Action: Create Enquiry (Subject: Transfer reversed - points credited back)

# ============================================================================
# CATEGORY 6: NO RECENT TRANSFER ENTRY
# ============================================================================
# User has sufficient points and KYC approved but hasn't initiated transfer

# Test Case 6.1: Has past Y transfers, sufficient points, no recent pending
Pooja Naik | 9812345695 | PC-025836 | KYC=P (BLOCKED by KYC!)
Note: This user is KYC=P so won't work. Need user with KYC=F

# Alternative for 6.1: Find user with KYC=F, old Y transfers, 900+ points
Expected: "Aapke paas sufficient points hain. App mein jaake redemption request initiate kijiye"
Action: Create Enquiry (Subject: Sufficient points available for redemption)

# ============================================================================
# CATEGORY 7: IDENTITY VERIFICATION TESTING
# ============================================================================

# Test Case 7.1: Calling from registered number (direct lookup)
Aarav Sharma | 9812345670 | PC-012345 | Calling from own number
Expected: Direct lookup, no confirmation needed
Flow: "मैं अभी आपकी जानकारी देख रही हूं..." → "Aarav ji, मैं अभी आपकी points redemption की जानकारी देख रही हूं।"

# Test Case 7.2: Calling from different number, provides Opus ID
User says: "मेरा Opus ID है PC zero two three four five six"
Expected:
1. Agent asks for Opus ID
2. Agent confirms: "आपका Opus ID P C 0 2 3 4 5 6 है, क्या यह सही है?"
3. Wait for YES
4. Then lookup: "मैं अभी आपकी जानकारी देख रही हूं..."
5. After success: "[Name] ji, मैं अभी आपकी points redemption की जानकारी देख रही हूं।"

# Test Case 7.3: Provides Opus ID with concatenated STT output
User says: "PC zero twothree fourzero one" (STT concatenates)
Expected: Normalization handles "twothree" → "23", "fourzero" → "40", "one" → "1"
Result: PC-023401 (normalized correctly)

# Test Case 7.4: Calling from different number, provides phone
User provides: "nine eight one two three four five six seven nine"
Expected:
1. Agent confirms: "आपका mobile number 9 8 1 2 3 4 5 6 7 9 है, क्या यह सही है?"
2. Wait for YES
3. Then lookup
4. After success: "[Name] ji, मैं अभी आपकी points redemption की जानकारी देख रही हूं।"

# ============================================================================
# COMPREHENSIVE TEST MATRIX (UPDATED)
# ============================================================================

# KYC BLOCKED (P/N/R) - Flow ends at Step 2:
# - PC-023456 (Diya Patel): KYC=P
# - PC-012340 (Ishita Mishra): KYC=N
# - PC-034567 (Arjun Singh): KYC=R
# - PC-058169 (Gaurav Chopra): KYC=P (even with good points)

# KYC APPROVED (F) + FIRST TIME + <5000 points:
# - PC-012345 (Aarav Sharma): ~300 points (has Y but low balance)
# - Find others with KYC=F, no Y, <5000 points

# KYC APPROVED + FIRST TIME + >=5000 points + Status codes:
# - PC-024680 (Myra Chauhan): KYC=F, Status Y, 8000+ points
# - Need to find: KYC=F, no prior Y, Status P, 5000+ points
# - Need to find: KYC=F, no prior Y, Status R, 5000+ points

# KYC APPROVED + REPEAT + <500 points:
# - PC-023401 (Vivaan Das): KYC=F, has Y, <500 points

# KYC APPROVED + REPEAT + >=500 points + Status codes:
# - PC-023401 (Vivaan Das): KYC=F, Status N, 800+ points (if has points)
# - PC-047058 (Riya Saxena): KYC=F, Status P
# - PC-056789 (Kabir Kumar): Check KYC, Status R
# - PC-089012 (Ananya Reddy): KYC=F, check latest status
# - Need: KYC=F, Status X

# ============================================================================
# BEST TEST CASES FOR EACH SCENARIO
# ============================================================================

# SCENARIO A: KYC blocks everything
Test: Call as 9812345671 (Diya Patel, PC-023456, KYC=P)
Voice: "मैं अपने points redeem नहीं कर पा रहा हूं"
Expected: After identity, immediately blocked by KYC P status

# SCENARIO B: KYC approved, first time, insufficient points
Test: Call as 9812345670 (Aarav Sharma, PC-012345, KYC=F, 300 points)
Voice: "Points redeem करना है"
Expected: After KYC passes, blocked by insufficient points (need 5000)

# SCENARIO C: KYC approved, repeat, sufficient points, Status N
Test: Call as 9812345680 (Vivaan Das, PC-023401, KYC=F, Status N)
Voice: "Redemption nahi ho raha"
Expected: After KYC and point check pass, Status N blocks (account issue)

# SCENARIO D: KYC approved, repeat, sufficient points, Status P
Test: Call as 9812345697 (Riya Saxena, PC-047058, KYC=F, Status P)
Voice: "Cash transfer pending hai kya?"
Expected: Status P → "24-48 hours wait kijiye"

# SCENARIO E: KYC approved, sufficient points, Status Y
Test: Call as 9812345677 (Ananya Reddy, PC-089012, KYC=F)
Voice: "Points redeem nahi ho rahe"
Expected: Status Y → "Transfer successful, check correct bank account"

# SCENARIO F: Identity confirmation flow
Test: Call from different number, say "PC zero two three four zero one"
Expected:
1. "Kya aap registered mobile number se call kar rahe hain?" → NO
2. "Opus ID ya phone number bataiye" → "PC 0234 01"
3. "आपका Opus ID P C 0 2 3 4 0 1 है, क्या यह सही है?" → YES
4. "मैं अभी आपकी जानकारी देख रही हूं..."
5. After lookup: "Vivaan ji, मैं अभी आपकी points redemption की जानकारी देख रही हूं।"
6. Then proceed with flow

# ============================================================================
# EXPECTED AGENT BEHAVIOR
# ============================================================================

# 1. Greeting and acknowledgment
# 2. Identity verification with confirmation (if not registered number)
# 3. Silent KYC check - blocks if not F
# 4. Silent cash transfer + point check
# 5. ONE consolidated response with diagnosis
# 6. Enquiry creation (internal, never announced)
# 7. Complaint creation (only if consent given, announce with 7-day timeline)
# 8. Additional support question: "क्या कुछ और सहायता कर सकती हूं?"
# 9. Closure: "Birla Opus के साथ जुड़े रहने के लिए धन्यवाद, आपका दिन शुभ रहे"

# ============================================================================
# CRITICAL UPDATES FROM OLD VERSION
# ============================================================================

# ADDED: Step 2 - KYC status check (mandatory, blocks if not F)
# CHANGED: Point threshold for repeat is 500 (was 5000 in error)
# CHANGED: Only LATEST transaction (by updated_at) is checked
# ADDED: Identity confirmation step for non-registered lookups
# ADDED: Personalized acknowledgment after successful lookup
# REMOVED: Concept of "no Y transfers but first time" confusion
#   - Now uses is_first_redemption flag from cash_transfer_tool
