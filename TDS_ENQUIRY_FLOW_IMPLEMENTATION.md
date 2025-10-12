# TDS Enquiry Flow Implementation

## Summary
Created a complete TDS-related enquiry flow to handle customer questions about receiving less money than expected or TDS (Tax Deducted at Source) concerns.

## Changes Made

### 1. Created `TDS_Related_Enquiry_OPTIMIZED.txt`
- **Location**: `data/Instructions/TDS_Related_Enquiry_OPTIMIZED.txt`
- **Purpose**: Structured instruction flow for handling TDS enquiries
- **Flow Steps**:
  1. **Identity Verification**: Uses common rules for consistency
  2. **Find Recent Successful Transfer**: Queries `cash_transfer.csv` for status='Y'
  3. **Confirm Transaction Details**: Extracts points, TDS, net_amount, compliance status
  4. **Check TDS Compliance**:
     - **Compliant='Y'**: 10% TDS explanation for transactions > Rs. 16,000
     - **Compliant='N'**: 20% TDS explanation due to missing PAN/Aadhar
  5. **Provide Transaction Breakdown**: Show exact amounts and dates
  6. **Offer Assistance**: Guide to update KYC if non-compliant
  7. **Create Enquiry**: Record for tracking purposes

### 2. Created `tds_enquiry_tool.py`
- **Location**: `src/tools/tds_enquiry_tool.py`
- **Purpose**: Tool to retrieve TDS information from cash transfer history
- **Function**: `tds_enquiry_tool(opus_pc_id)`
- **Returns**:
  - Transaction ID
  - Points redeemed
  - TDS amount and percentage
  - Net amount received
  - Compliance status (Y/N)
  - Transfer type (UPI/Bank)
  - Transaction dates
  - Helpful explanation messages

### 3. Updated `agent.py`
- Added import: `from tools.tds_enquiry_tool import tds_enquiry_tool`
- Added tool to Assistant's tool list
- Fixed `max_tool_steps` parameter in `AgentSession` (set to 15)

### 4. Updated `instruction_loader.py`
- Added mapping: `'TDS_ENQUIRY': 'TDS_Related_Enquiry_OPTIMIZED.txt'`

### 5. Updated `root_instruction.py`
- Added `TDS_ENQUIRY` to intent classification list

### 6. Intent Classification Already Set Up
- `intents.py` already includes TDS_ENQUIRY patterns (English, Hindi, Devanagari)
- `instruction_mapping.py` already includes TDS_ENQUIRY mapping

## Flow Logic Match with Flowchart

| Flowchart Step | Implementation | Status |
|---------------|----------------|--------|
| Find recent successful cash transfer | `cash_transfer_history_tool` filters status='Y' | ✅ |
| Confirm points redeemed | Extract `points` field from transaction | ✅ |
| Check 'Complaint' field | Check `compliant` field (Y/N) | ✅ |
| Compliant='Y' → 10% TDS message | Inform about standard TDS for >Rs.16k | ✅ |
| Compliant='N' → 20% TDS message | Inform about high TDS due to missing KYC | ✅ |
| Create TDS enquiry | Type: General/Others, Subject: TDS explanation | ✅ |

## Key Features

1. **Empathetic Response**: Acknowledges customer concern about less money received
2. **Transparent Breakdown**: Shows exact points, TDS amount, percentage, and net amount
3. **Clear Differentiation**: Explains difference between 10% and 20% TDS rates
4. **Actionable Guidance**: Encourages KYC completion for non-compliant accounts
5. **Record Keeping**: Creates enquiries for all TDS-related queries

## Testing Scenarios

### Test Case 1: Compliant Account (10% TDS)
- **User**: "मुझे कम पैसे मिले हैं"
- **Expected**: Show transaction with 10% TDS, explain Rs. 16,000 threshold

### Test Case 2: Non-Compliant Account (20% TDS)
- **User**: "TDS zyada kat gaya"
- **Expected**: Show transaction with 20% TDS, explain PAN/Aadhar needed

### Test Case 3: No Successful Transfer
- **User**: "कम पैसे क्यों आए?"
- **Expected**: "Aapka koi successful cash transfer nahi mila"

## Data Source
- **File**: `data/cash_transfer.csv`
- **Key Fields**:
  - `opus_pc_id`: Customer identifier
  - `status`: Transaction status (Y=Success)
  - `points`: Points redeemed
  - `tds`: TDS amount deducted
  - `tds_percentage`: 10 or 20
  - `net_amount`: Amount received after TDS
  - `compliant`: Y (compliant) or N (non-compliant)
  - `created_at`/`updated_at`: Transaction timestamps

## Next Steps
1. Test the flow with different compliance statuses
2. Verify Hindi/Hinglish responses sound natural
3. Ensure enquiry creation works properly
4. Test with various transaction amounts

## Notes
- The tool automatically finds the MOST RECENT successful transfer (status='Y')
- Sorts by `updated_at` to ensure latest transaction
- Provides clear explanation for both compliant and non-compliant accounts
- Does NOT create complaints (only enquiries) as TDS deduction is standard practice

