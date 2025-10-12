# QR Scanning Flow - Correct Implementation

## Overview
This document defines the correct QR scanning flow based on the actual business requirements.

---

## STEP 1: Identity Verification & User Type

1. Follow standard identity flow to identify customer (from `_COMMON_RULES.txt`)
2. Ask user type: "आप Painter हैं या Contractor?"
   - **Painter**: 13-digit Cash code (starts with CASH) - INSIDE bucket
   - **Contractor**: 12-digit Loyalty code (starts with LOY) - OUTSIDE bucket

---

## STEP 2: Check Code History FIRST

**Pre-lookup notice:** "मैं अभी इस code की जानकारी देख रही हूं, एक मिनट।"

**Tool call (silent):** `code_history_tool(user_type, caller_opus_pc_id)` 
- This retrieves the MOST RECENT scan attempt by this user
- Returns: coupon_code, product_name, pack_size, scan_date, status_code

**Inform user about found scan:**
"मैं देख रही हूं आपने [PRODUCT_NAME] [PACK_SIZE] का code [DATE] को scan किया था। क्या आप इसी code के बारे में पूछ रहे हैं?"

---

## STEP 3: Branch Based on User Response

### **Branch A: User says "हां" (YES - asking about this code)**

Check the status code and respond accordingly:

#### **Status Y (Successful)**
"यह code successfully scan हो गया था। Points कुछ समय में credit हो जाएंगे। कृपया app refresh कीजिए या थोड़ी देर बाद check कीजिए।"
- Create enquiry (internal)
- Close

#### **Status N (Invalid - QR Code Not Found on Propix)**
"हमें खेद है, यह code हमारे system में नहीं मिल रहा है। मैं आपके लिए complaint raise कर सकती हूं।"
- Ask consent → Create complaint
- Timeline: 7 days

#### **Status A (Already Used)**
"यह code किसी और customer ने पहले use कर लिया है। यह fraud case हो सकता है। क्या मैं complaint raise करूं?"
- Ask consent → Create complaint
- Timeline: 7 days

#### **Status E (Expired)**
"यह code expire हो चुका है। अब इससे points credit नहीं हो सकते।"
- Create enquiry (internal)
- Close

#### **Status P (Pending - Profile Verification Pending)**
"आपका profile verification pending है। कृपया अपने nearest TSS से contact कीजिए।"
- Create enquiry (internal)
- Close

#### **Status R (Rejected From Badge Approval)**
"आपका profile इस QR code को scan नहीं कर सकता। कृपया nearest TSM se संपर्क कीजिए। क्या मैं enquiry raise कर दूं?"
- Create enquiry
- Close

#### **Status G (Geo Restricted)**
"आप किसी geo-restricted area में scan कर रहे थे। कृपया वहां से कुछ दूर जाकर scan कीजिए।"
- Create enquiry (internal)
- Close

#### **Status U (Unmapped Loyalty Product Points)**
"इस [PRODUCT_NAME] code पर loyalty points mapped नहीं हैं।"
- Create enquiry (internal)
- Close

#### **Status X (Deactivated From Self-Enrollment)**
"आपका account deactivate हो गया है। कृपया TSM से संपर्क कीजिए।"
- Create enquiry (internal)
- Close

#### **Status Z (Rejected From Self-Enrollment)**
"आपका enrollment request reject हो गया है। कृपया TSM से संपर्क कीजिए।"
- Create enquiry (internal)
- Close

#### **Status I (Inactive - Deactivated QR Code)**
"यह QR code अभी process में है। कृपया 48 hours बाद scan कीजिए।"
- Create enquiry (internal)
- Close

#### **Status V (Invalid - Pending for Activation)**
"यह QR code अभी activation pending है। कृपया 7 days बाद scan कीजिए।"
- Create enquiry (internal)
- Close

#### **Status B (Non Birla Opus Code)**
"यह code Birla Opus Loyalty programme से related नहीं है। कृपया valid code scan कीजिए।"
- Create enquiry (internal)
- Close

#### **Status O (Carton Scanned)**
"आपने carton का code scan किया है। कृपया product bucket पर लिखा code scan कीजिए।"
- Create enquiry (internal)
- Close

---

### **Branch B: User says "नहीं" (NO - asking about different code)**

"ठीक है, कृपया मुझे वह code बताइए जिसके बारे में आप पूछ रहे हैं।"

#### **Step B1: Ask if code is readable**
"क्या वह code clear और readable है?"

##### **B1a: Code is UNREADABLE**
"ठीक है, मैं आपके लिए complaint raise करती हूं।"

Ask one by one:
1. "Product name क्या है?"
2. "Pack size क्या है?"
3. "Batch number क्या है?"

Create complaint with these details.
Timeline: 7 days

##### **B1b: Code is READABLE**
"कृपया वह code धीरे-धीरे बोलिए।"

**Collect code:** Listen carefully, then read back for confirmation.
"तो code है [CODE]. क्या यह सही है?"

Wait for confirmation.

**Special Case - Wrong Code Type:**
- If user is **Painter** and provides 12-digit LOY code:
  - "यह Loyalty points का code है जो Contractor के लिए है। Painters को bucket के अंदर वाला 13-digit CASH code scan करना चाहिए।"
  - Create enquiry (internal)
  - Close

- If user is **Contractor** and provides 13-digit CASH code:
  - "यह Cash code है जो Painter के लिए है। Contractors को bucket के बाहर वाला 12-digit LOY code scan करना चाहिए।"
  - Create enquiry (internal)
  - Close

**Code Validation Check:**
Use **NEW TOOL**: `validate_qr_code_tool(coupon_code)`
- This tool checks if code exists in `code_history_reference.csv`
- Returns: `{found: true/false, product_name: str, pack_size: str}`

###### **If code FOUND (valid):**
"यह code [PRODUCT_NAME] [PACK_SIZE] का है। कृपया app में manually यह code type करके scan कीजिए।"

Guide for manual entry:
- "App में scan option के साथ 'Enter Manually' का option होगा।"
- "Wahan code type karके submit kijiye।"

Ask: "क्या manual entry से scan हो गया?"
- If YES: "बहुत अच्छा!" → Create enquiry (internal) → Close
- If NO: "Manual entry भी काम नहीं कर रहा। मैं complaint raise करती हूं।" → Ask product/size/batch → Create complaint

###### **If code NOT FOUND (invalid):**
"यह code हमारे system में show नहीं हो रहा है। मैं आपके लिए complaint raise कर सकती हूं।"

Ask: "क्या मैं complaint raise करूं?"
- If YES: Ask product name, pack size, batch number → Create complaint → Timeline: 7 days
- If NO: "ठीक है।" → Close

---

## NEW TOOL REQUIRED

### `validate_qr_code_tool(coupon_code: str)`

**Purpose:** Check if a QR code exists in the reference database.

**Data Source:** `data/code_history_reference.csv`

**Logic:**
1. Search for `coupon_code` in the CSV
2. If found:
   - Return `{found: true, product_name: <from product_sku_name column>, pack_size: <extract from product name>}`
3. If not found:
   - Return `{found: false}`

**Note:** This is different from `code_history_tool` which checks scan history. This tool just validates if the code is a valid Birla Opus code.

---

## TOOLS MAPPING

**Existing Tools:**
- `code_history_tool(user_type, caller_opus_pc_id)` - Gets most recent scan by this user
- `customer_lookup_tool` - Customer identification
- `create_complaint_tool` - Create complaint
- `create_enquiry_tool` - Create enquiry (internal)

**New Tool:**
- `validate_qr_code_tool(coupon_code)` - Check if code exists in reference database

---

## STATUS CODE MAPPING

| Code | Meaning | Action Type |
|------|---------|-------------|
| Y | Successful | Enquiry (E) |
| N | Invalid (Not Found on Propix) | Complaint (C) |
| A | Already Used | Complaint (C) |
| E | Expired | Enquiry (E) |
| P | Pending | Enquiry (E) |
| R | Rejected Badge | Enquiry (E) |
| G | Geo Restricted | Enquiry (E) |
| U | Unmapped Points | Enquiry (E) |
| X | Deactivated | Enquiry (E) |
| Z | Rejected Enrollment | Enquiry (E) |
| I | Inactive | Enquiry (E) |
| V | Invalid (Pending Activation) | Enquiry (E) |
| B | Non Birla Opus | Enquiry (E) |
| O | Carton Scanned | Enquiry (E) |

**Action Types:**
- **E (Enquiry):** Create internal enquiry, inform user
- **C (Complaint):** Ask consent, then create complaint (7-day timeline)

---

## KEY DIFFERENCES FROM OLD FLOW

1. **Code history check happens FIRST** (before asking for code manually)
2. **Product verification happens at the START** (not after manual code collection)
3. **Manual code collection ONLY if user says NO** to the found scan
4. **New validation tool** separates "code exists in system" from "code scan history"
5. **Status codes drive the flow** (not generic troubleshooting steps)
6. **Specific Hindi responses** for each status code

---

## CRITICAL RULES

1. **ALWAYS check code history FIRST** using `code_history_tool`
2. **ALWAYS verify product/size/date** before asking if user is asking about it
3. **ONLY ask for manual code** if user says NO to the found scan
4. **Use status codes** to determine next steps (not generic error handling)
5. **Create complaints ONLY** for status N and A (after consent)
6. **Create enquiries** for all other statuses (internal, no user announcement)
7. **Manual entry guidance** comes ONLY for valid codes that user manually provides


