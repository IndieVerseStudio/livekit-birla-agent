# QR Scanning Flow - Complete Reimplementation Summary

## 🎯 What Was Changed

### **Core Flow Changes**

The entire QR scanning flow was **completely rewritten** to match the actual business requirements:

#### **OLD FLOW (INCORRECT):**
1. Ask for user type
2. Ask user to provide code manually
3. Read back code for confirmation
4. Check code history
5. Provide troubleshooting

#### **NEW FLOW (CORRECT):**
1. Ask for user type
2. **CHECK CODE HISTORY FIRST** using `code_history_tool`
3. **Show user what they scanned** (product, size, date)
4. Ask if they're asking about that scan
5. **If YES:** Handle based on status code
6. **If NO:** Then ask for manual code input
7. Validate code using new `validate_qr_code_tool`
8. Guide for manual entry or create complaint

---

## 📁 Files Created

### 1. **`QR_SCANNING_CORRECT_FLOW.md`**
Complete documentation of the correct business flow with all status codes and decision trees.

### 2. **`src/tools/validate_qr_code_tool.py`**
**NEW TOOL** to validate if a QR code exists in the reference database.

**Purpose:** Check if a customer-provided code is a valid Birla Opus code (not scan history).

**Function:**
```python
validate_qr_code_tool(coupon_code: str) -> Dict
```

**Returns:**
```python
{
    "found": True/False,
    "product_name": "Opus Gloss Enamel 1L",
    "pack_size": "1L",
    "coupon_code": "LOY4KFIWKESVR"
}
```

**Data Source:** `data/code_history_reference.csv`

### 3. **`data/Instructions/QR_Scanning_CORRECT.txt`**
Complete rewrite of the QR scanning prompt following the correct flow.

**Key Features:**
- ✅ Checks code history FIRST
- ✅ Product verification at START
- ✅ 14 status codes handled with specific Hindi responses
- ✅ Manual code collection ONLY when needed
- ✅ Separate validation tool for code existence
- ✅ Clear decision tree for complaints vs enquiries

---

## 🔄 Files Modified

### 1. **`src/agent.py`**
- Added import for `validate_qr_code_tool`
- Registered new tool in Assistant's tool list

### 2. **`src/tools/instruction_loader.py`**
- Updated `intent_to_file` mapping: `'QR_SCANNING': 'QR_Scanning_CORRECT.txt'`
- Updated `scenario_to_file` mapping: `'INVALID_BARCODE': 'QR_Scanning_CORRECT.txt'`

---

## 🔍 Key Differences from Old Flow

| Aspect | OLD FLOW ❌ | NEW FLOW ✅ |
|--------|------------|------------|
| **First Action** | Ask for code manually | Check code history |
| **Product Verification** | After manual code entry | At the START (from history) |
| **Manual Code Collection** | Always required | Only if user says NO or no history |
| **Code Validation** | Mixed with history check | Separate `validate_qr_code_tool` |
| **Status Handling** | Generic troubleshooting | 14 specific status code responses |
| **Hindi Responses** | Generic | Status-specific Devanagari text |

---

## 📊 Status Codes Handled

| Code | Meaning | Action | Hindi Response |
|------|---------|--------|---------------|
| **Y** | Successful | Enquiry | "Successfully scan हो गया था। Points credit होंगे।" |
| **N** | Not Found on Propix | Complaint | "System में नहीं मिल रहा है।" |
| **A** | Already Used | Complaint | "किसी और ने use कर लिया है।" |
| **E** | Expired | Enquiry | "Code expire हो चुका है।" |
| **P** | Profile Pending | Enquiry | "Profile verification pending है।" |
| **R** | Rejected | Enquiry | "Profile इस code को scan नहीं कर सकता।" |
| **G** | Geo Restricted | Enquiry | "Geo-restricted area में scan किया।" |
| **U** | Unmapped Points | Enquiry | "Loyalty points mapped नहीं हैं।" |
| **X** | Deactivated | Enquiry | "Account deactivate हो गया है।" |
| **Z** | Enrollment Rejected | Enquiry | "Enrollment request reject हुआ।" |
| **I** | Inactive | Enquiry | "48 hours बाद scan कीजिए।" |
| **V** | Pending Activation | Enquiry | "7 days बाद scan कीजिए।" |
| **B** | Non Birla Opus | Enquiry | "Birla Opus code नहीं है।" |
| **O** | Carton Scanned | Enquiry | "Carton का code है, bucket वाला scan कीजिए।" |

---

## 🛠 Tool Usage Pattern

### **Flow 1: User has scan history**
```
1. code_history_tool(user_type, caller_opus_pc_id)
   → Returns: {coupon_code, product_name, pack_size, date, status}

2. AI asks: "क्या आप इसी code के बारे में पूछ रहे हैं?"
   
3a. If YES → Handle based on status code → CLOSE
3b. If NO → Go to Flow 2
```

### **Flow 2: No history OR user says NO**
```
1. AI asks: "क्या code readable है?"

2a. If UNREADABLE:
    → Collect product/size/batch
    → create_complaint_tool
    → CLOSE

2b. If READABLE:
    → Collect code manually
    → validate_qr_code_tool(code)
    
    3a. If code FOUND (valid):
        → Guide for manual entry in app
        → Ask if successful
        → If NO: create_complaint_tool
        → CLOSE
    
    3b. If code NOT FOUND (invalid):
        → Ask consent
        → If YES: create_complaint_tool
        → CLOSE
```

---

## ✅ Testing Checklist

### **Test Scenario 1: User with scan history**
1. User says "QR scan नहीं हो रहा"
2. AI checks history: "आपने Opus Gloss Enamel 1L का code 19/10/24 को scan किया था। इसी के बारे में पूछ रहे हैं?"
3. User: "हां"
4. AI checks status and responds accordingly
5. ✅ **PASS** if AI provides status-specific response in Hindi

### **Test Scenario 2: User asking about different code**
1. AI shows history, asks confirmation
2. User: "नहीं, कोई और code है"
3. AI: "क्या code readable है?"
4. User: "हां"
5. AI: "कृपया code बोलिए"
6. User provides code
7. AI validates using `validate_qr_code_tool`
8. ✅ **PASS** if AI guides for manual entry (if valid) or creates complaint (if invalid)

### **Test Scenario 3: Unreadable code**
1. AI: "क्या code readable है?"
2. User: "नहीं, code damaged है"
3. AI asks: product name, pack size, batch number
4. AI creates complaint
5. ✅ **PASS** if complaint created with all details

### **Test Scenario 4: Wrong code type**
1. Painter provides LOY code (12-digit)
2. AI: "यह Loyalty code है Contractor के लिए। Bucket के अंदर वाला CASH code scan कीजिए।"
3. ✅ **PASS** if AI detects and informs correctly

---

## 🚀 Deployment Notes

1. **Backup Old Flow:** The old `QR_Scanning_OPTIMIZED.txt` is kept as backup
2. **New Tool Registered:** `validate_qr_code_tool` is now available to the LLM
3. **Data Source:** Uses existing `data/code_history_reference.csv`
4. **Imports Verified:** ✅ All imports successful
5. **Ready to Test:** Agent can be run with `uv run agent.py dev`

---

## 📝 Next Steps

1. **Test with real users** on the playground
2. **Monitor logs** for tool calls and responses
3. **Verify status code handling** for each scenario
4. **Check complaint/enquiry creation** accuracy
5. **Validate manual entry flow** guidance

---

## 🔧 Maintenance Notes

- **Reference Data:** `code_history_reference.csv` must be kept up-to-date
- **Status Codes:** Any new status codes must be added to both the tool and prompt
- **Hindi Responses:** All direct user-facing text is in Devanagari
- **Tool Chain:** `code_history_tool` → status handling OR `validate_qr_code_tool` → manual entry

---

**Implementation Date:** October 12, 2025  
**Status:** ✅ Complete - Ready for Testing

