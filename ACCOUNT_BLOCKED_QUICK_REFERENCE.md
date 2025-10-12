# Account Blocked Flow - Quick Reference Card

## Tool Call Sequence

```python
# 1. Identity Verification
customer_lookup_tool() or customer_lookup_by_opus_id_tool()
# Extract: opus_id, customer_name

# 2. Check Block Status (SILENT)
result = account_block_status_tool(opus_id=opus_id)
block_status = result["block"]["status"]  # U, A, M, P
advice = result["advice"]
timeline_info = result["timeline_info"]
block_through = result["block"]["block_through"]  # O, S, None
block_through_label = result["block"]["block_through_label"]

# 3. Parse and Respond (see table below)

# 4. Create Record (SILENT)
create_record_from_account_block(
    opus_id=opus_id,
    customer_name=customer_name,
    block_status=block_status,
    advice_types=[adv["type"] for adv in advice],
    timeline_info=timeline_info,
    block_through_label=block_through_label
)

# 5. If complaint needed and user consents:
complaint = create_complaint_tool(
    opus_id=opus_id,
    customer_name=customer_name,
    complaint_type="standard",
    subject=proposed["subject"],
    issue_description=proposed["issue_description"],
    priority="standard"
)
# Announce: complaint_number, 7-day timeline, SMS confirmation
```

## Decision Matrix

| Status | Hours Since | Advice Type | Action | Record Type | User Informed? |
|--------|-------------|-------------|--------|-------------|----------------|
| U (Unblocked) | N/A | NOT_BLOCKED | Explain not blocked, suggest troubleshooting | Enquiry | ❌ Silent |
| A (Auto) | < 48 | WAIT_UNTIL_48_HOURS | Explain reason + timeline + guidance | Enquiry | ❌ Silent |
| A (Auto) | ≥ 48 | RAISE_COMPLAINT_OVER_48_HOURS | Ask consent → Create complaint | Complaint | ✅ Yes (number) |
| M (Manual) | Any | RAISE_COMPLAINT_MANUAL_BLOCK | Ask consent → Create complaint + TSM advice | Complaint | ✅ Yes (number) |
| P (Permanent) | Any | RAISE_COMPLAINT_PERMANENT_BLOCK | Ask consent → Create complaint | Complaint | ✅ Yes (number) |
| Unknown | Any | UNKNOWN_BLOCK_STATUS | Ask consent → Create complaint | Complaint | ✅ Yes (number) |

## Response Templates (Hindi)

### Unblocked (U)
```
"मुझे check करने पर पता चला है कि आपका account currently blocked नहीं है। 
अगर आपको login करने में problem आ रही है, तो कृपया app को close करके 
फिर से try करें, या अपना password reset करने की कोशिश करें।"
```

### Auto-Block < 48 Hours (A + Wait)
```
"[Name], मुझे check करने पर पता चला है कि आपका account 
[reason: OTP/scans] हुआ है।

यह automatic block है और [expected_auto_unblock_date] तक 
automatically unblock हो जाएगा। आपको बस [X hours] और wait करना होगा।

[IF SCANS:]
आगे चलके इन बातों का ध्यान रखें:
- Contractor को 12-digit L code scan करना है (outside bag में)
- Painter को 13-digit C code scan करना है (inside packet में)
- एक code को सिर्फ एक बार scan करें
- proper lighting में scan करें

[IF OTP:]
आगे चलके unnecessary OTP requests avoid करें।"
```

### Auto-Block ≥ 48 Hours (A + Complaint)
```
"[Name], मुझे check करने पर पता चला है कि आपका account 
automatically block हुआ था, लेकिन 48 hours से ज़्यादा हो गए हैं 
और अब तक unblock नहीं हुआ है।

इस case में मुझे backend team को investigation के लिए 
complaint raise करनी होगी। क्या मैं आपके लिए complaint raise कर दूं?"

[IF YES:]
"जी, मैंने आपकी complaint raise कर दी है। 
आपका complaint number है [NUMBER]। 
यह 7 दिन में resolve हो जाएगा। 
आपको SMS confirmation भी मिलेगा।"

[IF NO:]
"ठीक है। अगर आपको बाद में complaint raise करनी हो 
तो आप हमें फिर से contact कर सकते हैं।"
```

### Manual Block (M)
```
"[Name], मुझे check करने पर पता चला है कि आपका account 
backend team द्वारा [block_date] को manually block किया गया है।

यह automatic unblock नहीं होता। इसको unblock करने के लिए 
TSM या territory team का decision चाहिए होगा।

मैं आपके लिए complaint raise कर सकती हूं जिससे backend team 
investigation करेगी। साथ ही, आप अपने नज़दीकी dealer से TSM का 
number लेकर उनसे भी situation explain कर सकते हैं।

क्या मैं आपके लिए complaint raise कर दूं?"

[IF YES:]
"जी, मैंने आपकी complaint raise कर दी है। 
आपका complaint number है [NUMBER]। 
Backend team 7 दिन में इसको investigate करेगी।

इसके साथ-साथ आप अपने TSM से भी contact करें 
ताकि जल्दी resolution हो सके।"

[IF NO:]
"ठीक है। आप अपने dealer से TSM का contact number ज़रूर लें 
और उनसे situation explain करें। वो इसमें help कर सकते हैं।"
```

### Permanent Block (P)
```
"[Name], माफी चाहूंगी, मुझे check करने पर पता चला है कि 
आपका account permanently blocked है।

यह usually तब होता है जब account में multiple automatic blocks 
आ चुके हों या कोई serious violation detect हुआ हो।

इस situation में मुझे backend team को investigation के लिए 
complaint raise करनी होगी। क्या मैं आपके लिए complaint raise कर दूं?"

[IF YES:]
"जी, मैंने आपकी complaint raise कर दी है। 
आपका complaint number है [NUMBER]। 
Backend team 7 दिन में investigation करके इसका resolution बताएगी। 
आपको SMS confirmation भी मिलेगा।"

[IF NO:]
"ठीक है। लेकिन इस case में complaint raise करना ज़रूरी है। 
अगर आपको बाद में करनी हो तो हमें फिर से contact करें।"
```

## Block Reason Mappings

| Code | Label | Explanation (Hindi) |
|------|-------|---------------------|
| O | OTP related activity | "लगातार OTP requests की वजह से temporarily block" |
| S | Suspicious/Incorrect scans | "multiple गलत या suspicious scans की वजह से" |

## Guidance by Block Type

### Scan-related (S)
```
आगे चलके इन बातों का ध्यान रखें:
- Contractor को 12-digit L code scan करना है (outside bag में)
- Painter को 13-digit C code scan करना है (inside packet में)
- एक code को सिर्फ एक बार scan करें
- proper lighting में scan करें
```

### OTP-related (O)
```
आगे चलके unnecessary OTP requests avoid करें।
```

### Manual Block (M)
```
आप अपने नज़दीकी dealer से TSM का number लेकर 
उनसे भी situation explain कर सकते हैं।
```

## Complaint Details

**Complaint Type:** `standard`
**Priority:** `standard`
**Timeline:** 7 days
**Confirmation:** SMS sent to customer

### Complaint Subject Templates
- Auto-block > 48hrs: `"Auto-block not cleared after 48 hours"`
- Manual block: `"Manual block - TSM review needed"`
- Permanent block: `"Permanent block - investigation needed"`
- Unknown: `"Unknown block status - investigation needed"`

## Critical Rules

✅ **DO:**
- Run `account_block_status_tool` SILENTLY after identity verification
- Provide ONE consolidated response after all tools complete
- Ask consent before creating complaints
- Announce complaint numbers with 7-day timeline
- Provide educational guidance for auto-blocks
- Mention TSM contact for manual blocks
- Create enquiries silently (never announce)

❌ **DON'T:**
- Mention tool names to user
- Announce enquiry numbers
- Create complaints without consent
- Repeat the pre-lookup notice
- Cut off sentences mid-way
- Translate "Contractor" or "Painter"
- Use Latin script for Hindi

## Closure Flow

```
Ask: "क्या कुछ और सहायता कर सकती हूं?"

Listen:
├─ New issue → Reclassify intent
├─ Same issue → Address questions
└─ No help → Close

Close: "Birla Opus के साथ जुड़े रहने के लिए धन्यवाद, 
       आपका दिन शुभ रहे।"
```

## Timeline Information

### Auto-Block
- **Expected unblock:** `timeline_info["expected_auto_unblock_date"]`
- **Hours since block:** `timeline_info["hours_since_block"]`
- **Block date:** `timeline_info["block_date"]`

### Calculation
```python
remaining_hours = 48 - timeline_info["hours_since_block"]
if remaining_hours > 0:
    # Within 48 hours → Wait
    # Provide expected_auto_unblock_date
else:
    # Over 48 hours → Complaint
    # Ask for consent
```

## Example Conversation Flow

```
Agent: "Namaste, welcome to Birla Opus. Mera naam Anjali hai, 
        kaise sahayata kar sakti hun aapki?"
User: "Mera account block ho gaya hai"
Agent: [Classify intent → ACCOUNT_BLOCKED]
       "जी मैं समझ गयी, आप निश्चिंत रहिए, मैं आपकी पूरी सहायता करूंगी"
       [Load instructions]
       
       "क्या आप अपने registered mobile number से call कर रहे हैं?"
User: "Haan"
Agent: "मैं अभी आपकी जानकारी देख रही हूं, कृपया कुछ समय दीजिए।"
       [Run: hardcoded_context_tool, customer_lookup_tool] ← SILENT
       [Run: account_block_status_tool] ← SILENT
       
       [Parse result: status=A, hours=30, block_through=S]
       
       "Rajesh ji, मुझे check करने पर पता चला है कि आपका account 
        multiple गलत या suspicious scans की वजह से हुआ है।
        
        यह automatic block है और 2025-10-14 तक automatically 
        unblock हो जाएगा। आपको बस 18 hours और wait करना होगा।
        
        आगे चलके इन बातों का ध्यान रखें:
        - Contractor को 12-digit L code scan करना है (outside bag में)
        - एक code को सिर्फ एक बार scan करें
        - proper lighting में scan करें
        
        क्या कुछ और सहायता कर सकती हूं?"
User: "Nahi, thank you"
Agent: "Birla Opus के साथ जुड़े रहने के लिए धन्यवाद, 
        आपका दिन शुभ रहे।"
```

---

**File:** `data/Instructions/Account_Blocked_OPTIMIZED.txt`
**Last Updated:** October 12, 2025
**Status:** ✅ Production Ready

