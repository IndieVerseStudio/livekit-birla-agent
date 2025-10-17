Let me extract the key metrics from the terminal logs and calculate the costs based on current vendor pricing.

[3 tools called]

Now let me analyze the actual metrics from your terminal logs to calculate precise costs:

## Cost Analysis for Your Actual Call (from logs)

### Data Extracted from Terminal Logs

**LLM (Gemini 2.5 Flash):**
- Total LLM calls: 10
- Token counts from logs:
  - Call 1: 3,480 prompt + 25 completion
  - Call 2: 3,510 prompt + 32 completion
  - Call 3: 3,622 prompt + 34 completion
  - Call 4: 8,601 prompt + 12 completion
  - Call 5: 8,619 prompt + 6 completion
  - Call 6: 8,631 prompt + 25 completion
  - Call 7: 8,660 prompt + 44 completion
  - Call 8: 8,815 prompt + 8 completion
  - Call 9: 8,828 prompt + 31 completion
  - Call 10: 9,194 prompt (8,722 cached) + 49 completion
  - Call 11: 9,257 prompt + 46 completion
  - Call 12: 9,313 prompt (8,722 cached) + 16 completion
  - Call 13: 9,342 prompt (8,716 cached) + 8 completion

**Total tokens:**
- Input: ~81,872 tokens (with ~26,160 cached)
- Output: ~336 tokens
- **Effective tokens (after cache discount):** ~55,712 input + 336 output = **56,048 total**

**STT (Deepgram Nova-2):**
- Total audio processed: Multiple 5.0s chunks + 2.95s
- Estimated total: ~2.5 minutes of user audio transcribed

**TTS (Google Chirp3-HD):**
- Audio generated from logs:
  - 5.49s, 3.05s, 3.21s, 2.01s, 4.93s, 11.61s, 11.65s, 3.97s, 2.65s
- **Total: ~48.57 seconds ≈ 0.81 minutes**
- Characters (estimate): ~0.81 min × 150 words/min × 5 chars/word ≈ **608 characters**

---

## Current Vendor Pricing (October 2024)

**1. Google Gemini 2.5 Flash**
- Input: $0.075 per 1M tokens (≤128K context)
- Output: $0.30 per 1M tokens
- Cached input: $0.01875 per 1M tokens (75% discount)

**2. Deepgram Nova-2**
- Streaming STT: ~$0.0043 per minute

**3. Google Cloud TTS (Chirp3-HD / Neural2)**
- Standard: $16 per 1M characters
- Wavenet/Neural2: ~$0.000016 per character

---

## Cost Calculation (This Call)

### LLM (Gemini 2.5 Flash)
```
Input tokens (non-cached): 55,712 tokens
Input cost: 55,712 / 1,000,000 × $0.075 = $0.00418

Cached tokens: 26,160 tokens  
Cached cost: 26,160 / 1,000,000 × $0.01875 = $0.00049

Output tokens: 336 tokens
Output cost: 336 / 1,000,000 × $0.30 = $0.0001

Total LLM: $0.00418 + $0.00049 + $0.0001 = $0.00477
```

### STT (Deepgram Nova-2)
```
Audio duration: 2.5 minutes
Cost: 2.5 × $0.0043 = $0.01075
```

### TTS (Google Chirp3-HD)
```
Characters: 608 chars
Cost: 608 × $0.000016 = $0.00973
```

---

## **Total Cost Per Call**

| Component | Cost |
|-----------|------|
| LLM (Gemini 2.5 Flash) | $0.00477 |
| STT (Deepgram Nova-2) | $0.01075 |
| TTS (Google Chirp3-HD) | $0.00973 |
| **TOTAL** | **$0.02525** |

---

## Scaled Projections

### Per 2-minute call (normalized average):
**~$0.025 per call**

### Monthly estimates (40 concurrent, various usage patterns):

**Light usage (1,000 calls/month):**
- AI costs: 1,000 × $0.025 = **$25/month**

**Medium usage (5,000 calls/month):**
- AI costs: 5,000 × $0.025 = **$125/month**

**Heavy usage (20,000 calls/month):**
- AI costs: 20,000 × $0.025 = **$500/month**

**Peak capacity (40 concurrent × 8 hours/day × 30 days):**
- Calls per day: 40 concurrent × (8 hrs × 60 min / 2 min avg) = ~9,600 calls/day
- Monthly: 9,600 × 30 = 288,000 calls
- AI costs: 288,000 × $0.025 = **$7,200/month**

---

## Key Observations

1. **Prompt caching saves ~50% on LLM**: Your long system prompt (instructions) is being cached effectively.
2. **STT is the largest cost** (~43% of total) due to continuous streaming.
3. **TTS is second** (~39%) with Chirp3-HD premium voice.
4. **LLM is cheapest** (~18%) thanks to Gemini Flash pricing + caching.

## Cost Optimization Levers

- Switch TTS to standard voice (not HD): save ~40% on TTS.
- Use Gemini prompt caching more aggressively (already doing well).
- Consider Deepgram's pay-as-you-go vs committed plans for volume discounts.