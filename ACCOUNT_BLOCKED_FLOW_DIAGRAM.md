# Account Blocked Flow - Visual Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                     ACCOUNT BLOCKED FLOW                             │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ STEP 1: IDENTITY VERIFICATION                                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  Ask: "क्या आप अपने registered mobile number से call कर रहे हैं?" │
│                                                                       │
│         ┌─────────────┐                   ┌─────────────┐           │
│         │     YES     │                   │     NO      │           │
│         └──────┬──────┘                   └──────┬──────┘           │
│                │                                 │                   │
│                ▼                                 ▼                   │
│    Pre-lookup notice (ONCE)         Ask for Opus/UID or Phone       │
│    "मैं अभी आपकी जानकारी..."      Then pre-lookup notice           │
│                │                                 │                   │
│                ▼                                 ▼                   │
│    hardcoded_context_tool          customer_lookup_by_opus_id_tool  │
│    customer_lookup_tool                                              │
│                │                                 │                   │
│                └────────────┬────────────────────┘                   │
│                             ▼                                        │
│                Extract: opus_id, customer_name, mobile               │
│                                                                       │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│ STEP 2: CHECK BLOCK STATUS (SILENT)                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│           account_block_status_tool(opus_id=opus_id)                 │
│                             │                                        │
│                             ▼                                        │
│         ┌───────────────────────────────────┐                       │
│         │  Returns: block.status, advice[]  │                       │
│         │  U, A, M, P, or error             │                       │
│         └───────────────┬───────────────────┘                       │
│                         │                                            │
└─────────────────────────┼────────────────────────────────────────────┘
                          │
      ┌───────────────────┼───────────────────┐
      │                   │                   │
      ▼                   ▼                   ▼
┌──────────┐        ┌──────────┐       ┌──────────┐
│  U/Empty │        │    A     │       │  M / P   │
│ Unblocked│        │Automatic │       │ Manual / │
│          │        │  Block   │       │Permanent │
└────┬─────┘        └────┬─────┘       └────┬─────┘
     │                   │                   │
     │              ┌────┴────┐              │
     │              │         │              │
     │              ▼         ▼              │
     │         < 48 hrs   ≥ 48 hrs          │
     │          (wait)   (complaint)         │
     │              │         │              │
     ▼              ▼         ▼              ▼
     │              │         │              │
     │              │         │              │
┌────┴──────────────┴─────────┴──────────────┴─────┐
│ STEP 3: PROVIDE RESPONSE & ACTION                │
└───────────────────────────┬───────────────────────┘
                            │
                            ▼

╔═══════════════════════════════════════════════════════════════════╗
║ RESPONSE PATH: UNBLOCKED (U)                                      ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                    ║
║ Response:                                                          ║
║ "मुझे check करने पर पता चला है कि आपका account                 ║
║  currently blocked नहीं है। अगर आपको login करने में              ║
║  problem आ रही है, तो कृपया app को close करके..."               ║
║                                                                    ║
║ Action:                                                            ║
║ • create_record_from_account_block() [SILENT → Enquiry]          ║
║ • No announcement to user                                          ║
║                                                                    ║
╚═══════════════════════════════════════════════════════════════════╝

╔═══════════════════════════════════════════════════════════════════╗
║ RESPONSE PATH: AUTOMATIC BLOCK < 48 HRS (A + WAIT)               ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                    ║
║ Response:                                                          ║
║ "[Name], मुझे check करने पर पता चला है कि आपका                 ║
║  account [reason: OTP/Scans] हुआ है।                              ║
║                                                                    ║
║  यह automatic block है और [expected_auto_unblock_date]           ║
║  तक automatically unblock हो जाएगा।                              ║
║  आपको बस [remaining hours] और wait करना होगा।"                 ║
║                                                                    ║
║ If block_through == "S" (Scans):                                  ║
║ + Guidance on correct scanning:                                   ║
║   - Contractor: 12-digit L code (outside bag)                     ║
║   - Painter: 13-digit C code (inside packet)                      ║
║   - Scan only once, proper lighting                               ║
║                                                                    ║
║ If block_through == "O" (OTP):                                    ║
║ + "आगे चलके unnecessary OTP requests avoid करें।"                ║
║                                                                    ║
║ Action:                                                            ║
║ • create_record_from_account_block() [SILENT → Enquiry]          ║
║ • No announcement to user                                          ║
║                                                                    ║
╚═══════════════════════════════════════════════════════════════════╝

╔═══════════════════════════════════════════════════════════════════╗
║ RESPONSE PATH: AUTOMATIC BLOCK ≥ 48 HRS (A + COMPLAINT)          ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                    ║
║ Response:                                                          ║
║ "[Name], मुझे check करने पर पता चला है कि आपका                 ║
║  account automatically block हुआ था, लेकिन 48 hours से           ║
║  ज़्यादा हो गए हैं और अब तक unblock नहीं हुआ है।                ║
║                                                                    ║
║  इस case में मुझे backend team को investigation के               ║
║  लिए complaint raise करनी होगी।                                  ║
║                                                                    ║
║  क्या मैं आपके लिए complaint raise कर दूं?"                       ║
║                                                                    ║
║ ┌─────────────────────┐              ┌─────────────────────┐      ║
║ │   User says YES     │              │   User says NO      │      ║
║ └──────────┬──────────┘              └──────────┬──────────┘      ║
║            │                                    │                  ║
║            ▼                                    ▼                  ║
║  • create_record... (SILENT)          "ठीक है। अगर आपको          ║
║  • create_complaint_tool()            बाद में complaint raise     ║
║  • Get complaint_number               करनी हो तो हमें फिर से     ║
║            │                          contact करें।"               ║
║            ▼                                                       ║
║  "जी, मैंने आपकी complaint                                       ║
║   raise कर दी है।                                                 ║
║   आपका complaint number है                                        ║
║   [complaint_number]।                                             ║
║   यह 7 दिन में resolve होगा।                                     ║
║   आपको SMS confirmation भी मिलेगा।"                              ║
║                                                                    ║
╚═══════════════════════════════════════════════════════════════════╝

╔═══════════════════════════════════════════════════════════════════╗
║ RESPONSE PATH: MANUAL BLOCK (M)                                   ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                    ║
║ Response:                                                          ║
║ "[Name], मुझे check करने पर पता चला है कि आपका                 ║
║  account backend team द्वारा [block_date] को manually            ║
║  block किया गया है।                                               ║
║                                                                    ║
║  यह automatic unblock नहीं होता। इसको unblock करने के           ║
║  लिए TSM या territory team का decision चाहिए होगा।              ║
║                                                                    ║
║  मैं आपके लिए complaint raise कर सकती हूं जिससे                  ║
║  backend team investigation करेगी। साथ ही, आप अपने               ║
║  नज़दीकी dealer से TSM का number लेकर उनसे भी                     ║
║  situation explain कर सकते हैं।                                   ║
║                                                                    ║
║  क्या मैं आपके लिए complaint raise कर दूं?"                       ║
║                                                                    ║
║ ┌─────────────────────┐              ┌─────────────────────┐      ║
║ │   User says YES     │              │   User says NO      │      ║
║ └──────────┬──────────┘              └──────────┬──────────┘      ║
║            │                                    │                  ║
║            ▼                                    ▼                  ║
║  • create_complaint_tool()            "ठीक है। आप अपने dealer     ║
║  • Get complaint_number               से TSM का contact number     ║
║            │                          ज़रूर लें और उनसे           ║
║            ▼                          situation explain करें।      ║
║  "जी, मैंने आपकी complaint           वो इसमें help कर सकते हैं।"  ║
║   raise कर दी है।                                                 ║
║   आपका complaint number है                                        ║
║   [complaint_number]।                                             ║
║   Backend team 7 दिन में                                          ║
║   investigate करेगी।                                              ║
║                                                                    ║
║   इसके साथ-साथ आप अपने TSM                                       ║
║   से भी contact करें ताकि                                         ║
║   जल्दी resolution हो सके।"                                       ║
║                                                                    ║
╚═══════════════════════════════════════════════════════════════════╝

╔═══════════════════════════════════════════════════════════════════╗
║ RESPONSE PATH: PERMANENT BLOCK (P)                                ║
╠═══════════════════════════════════════════════════════════════════╣
║                                                                    ║
║ Response:                                                          ║
║ "[Name], माफी चाहूंगी, मुझे check करने पर पता                    ║
║  चला है कि आपका account permanently blocked है।                  ║
║                                                                    ║
║  यह usually तब होता है जब account में multiple                   ║
║  automatic blocks आ चुके हों या कोई serious violation             ║
║  detect हुआ हो।                                                    ║
║                                                                    ║
║  इस situation में मुझे backend team को investigation             ║
║  के लिए complaint raise करनी होगी।                               ║
║                                                                    ║
║  क्या मैं आपके लिए complaint raise कर दूं?"                       ║
║                                                                    ║
║ ┌─────────────────────┐              ┌─────────────────────┐      ║
║ │   User says YES     │              │   User says NO      │      ║
║ └──────────┬──────────┘              └──────────┬──────────┘      ║
║            │                                    │                  ║
║            ▼                                    ▼                  ║
║  • create_complaint_tool()            "ठीक है। लेकिन इस case      ║
║  • Get complaint_number               में complaint raise          ║
║            │                          करना ज़रूरी है। अगर          ║
║            ▼                          आपको बाद में करनी हो तो    ║
║  "जी, मैंने आपकी complaint           हमें फिर से contact करें।"  ║
║   raise कर दी है।                                                 ║
║   आपका complaint number है                                        ║
║   [complaint_number]।                                             ║
║   Backend team 7 दिन में                                          ║
║   investigation करके resolution                                   ║
║   बताएगी। आपको SMS                                               ║
║   confirmation भी मिलेगा।"                                        ║
║                                                                    ║
╚═══════════════════════════════════════════════════════════════════╝

                            │
                            │ (All paths converge)
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│ STEP 4: ADDITIONAL SUPPORT & CLOSURE                                │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  Ask: "क्या कुछ और सहायता कर सकती हूं?"                             │
│                                                                       │
│         ┌──────────────┬──────────────┬──────────────┐              │
│         ▼              ▼              ▼              ▼               │
│    New Issue    Same Issue     Follow-up       No Help              │
│    (reclassify)  (answer Q)   (clarify)      (closure)               │
│         │              │              │              │               │
│         └──────────────┴──────────────┴──────────────┘               │
│                             │                                        │
│                             ▼                                        │
│            Closure: "Birla Opus के साथ जुड़े रहने                   │
│                     के लिए धन्यवाद,                                 │
│                     आपका दिन शुभ रहे।"                              │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════

KEY PRINCIPLES:

✓ Pre-lookup notice said ONCE before first tool execution
✓ All tools run SILENTLY after the notice
✓ ONE consolidated response after all tools complete
✓ Enquiries created silently, NEVER announced
✓ Complaints require consent, ALWAYS announced with number
✓ Mix Hindi/English naturally (Devanagari for Hindi)
✓ "Contractor" and "Painter" never translated
✓ 7-day timeline for all complaints
✓ TSM guidance for manual blocks
✓ Educational guidance for auto-blocks (scans/OTP)

═══════════════════════════════════════════════════════════════════════

TOOL SEQUENCE:

Identity → account_block_status_tool → [Response] → 
create_record_from_account_block (silent) → 
[if complaint needed] → Ask consent → 
[if YES] → create_complaint_tool → Announce → 
Additional Support → Closure

═══════════════════════════════════════════════════════════════════════
```

