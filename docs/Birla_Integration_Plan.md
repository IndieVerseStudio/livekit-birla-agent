## Birla Voice Agent – Integration Plan (Call-Ready)

### Scope
End-to-end plan to replace CSV/JSON mocks with Birla production systems, define contracts, deploy a scalable real-time agent over LiveKit, and validate at ~40 concurrent calls.

---

## Timeline (6–8 weeks, parallelizable)

### Week 1 – Discovery & Contracts
- **Source systems**: customer master, KYC, QR/code scans, cash/points transfers, account blocks, complaint/enquiry.
- **Non-functional**: auth model, IP allowlist/mTLS, rate limits/quotas, error catalog, SLAs.
- **Deliverables**: OpenAPI v1 (draft), sandbox credentials, sample payloads mirroring current CSVs.

### Weeks 2–3 – Adapter API & Agent Integration
- **Build Birla Adapter API** (REST façade in your preferred stack) exposing stable, versioned endpoints.
- **Swap tools** in `src/tools/*` to HTTP using `httpx` while preserving response shapes used by the LLM.
- **Deliverables**: running staging Adapter, env vars documented, updated tools with retries/timeouts.

### Week 4 – E2E Staging Pilot
- **Pilot**: 10–15 concurrent sessions; validate functional flows + error handling.
- **Metrics**: p95 latency per adapter call ≤ 300 ms; end-to-end turn p95 ≤ 2.0 s.

### Week 5 – Telephony / Frontend (optional)
- **Wire** SIP trunk or web embed; confirm join/handoff/recording requirements.

### Week 6 – Security & Governance
- **Checks**: mTLS, OAuth scopes, secrets management, PII handling, masking, retention/logging policies.

### Week 7 – Load & Failover
- **Target**: 40 concurrent calls. Chaos tests (kill a worker), vendor 429 handling, brownout drills.

### Week 8 – Production Rollout
- **Canary → phased ramp**, dashboards/alerts, on-call runbook, rollback plan.

---

## Bill of Materials (BoM)

- **LiveKit**: Cloud SFU (rooms, media) or self-hosted. Optional: recording.
- **AI vendors** (current wiring in `src/agent.py`):
  - **LLM**: Google Gemini (`google.LLM`).
  - **STT**: Deepgram (`deepgram.STT`) [Google STT available].
  - **TTS**: Google TTS (`google.TTS`) [Cartesia/Sarvam wired but optional].
- **Runtime/Infra**:
  - Agent Worker containers (Python) – 2–3 pods initially, autoscale to ~6.
  - Birla Adapter API – REST façade over internal DBs/services.
  - Secret store (Vault/KMS), HTTPS certs, optional mTLS.
- **Observability**: logs, metrics, traces (Grafana/Cloud); uptime checks.
- **Telephony** (optional): SIP trunk or LiveKit Telephony.
- **CI/CD & Security**: container registry, image signing, SAST/DAST, dependency scanning.

---

## API Structure – Birla Adapter Service (v1)

### Principles
- **Auth**: OAuth2 client-credentials or HMAC; pair with **mTLS + IP allowlist**.
- **Versioning**: `/v1/*` paths; backward compatibility for minor changes.
- **Errors**: consistent shape `{ code, message, details?, request_id }` with 4xx/5xx semantics.
- **Idempotency** (writes): `Idempotency-Key` header.
- **SLO**: p95 ≤ 300 ms per call; include `X-Request-Id` for correlation.

### Endpoint inventory (shapes match current tools)

- `GET /v1/customers?mobile=…` – used by `verify_phone_number` / `customer_lookup`
```json
{ "success": true, "is_registered": true, "accounts": [ { "opusId": "OPU123", "name": "…" } ] }
```

- `GET /v1/customers/{opusId}/kyc` – used by `kyc_status_checker_tool`
```json
{ "kyc_status": "APPROVED", "timeline_info": [], "recommendation": "…", "message": "…" }
```

- `GET /v1/codes/history?opusId=…&from=…&to=…` (or `?mobile=…`) – `code_history_tool`
```json
{ "entries": [], "summary": "…", "advice": ["…"], "requires_kyc_check": false, "derived": { }, "message": "…" }
```

- `GET /v1/cash-transfers?opusPcId=…&limit=3` – `cash_transfer_history_tool`
```json
{ "entries": [], "summary": "…", "point_balance": 1234, "redemption_eligibility": { "eligible": true, "reason": "…" }, "advice": ["…"], "message": "…" }
```

- `GET /v1/accounts/{opusId}/block-status` – `account_block_status_tool`
```json
{ "customer": { }, "block": { }, "timeline_info": [], "recommendation": "…", "advice": ["…"], "message": "…" }
```

- `POST /v1/records/complaints` – `create_complaint_tool`
```json
{ "id": "CMP-001", "status": "CREATED", "message": "Complaint logged" }
```

- `POST /v1/records/enquiries` – `create_enquiry_tool`
```json
{ "id": "ENQ-001", "status": "CREATED", "message": "Enquiry created" }
```

### Standard error shape
```json
{ "code": "RESOURCE_NOT_FOUND", "message": "…", "details": { }, "request_id": "…" }
```

### Pagination & filtering
- Use `limit`, `cursor` (opaque), and filters like `from`, `to`, `mobile`, `opusId`.
- Response includes `{ items: […], next_cursor: "…" }` when applicable.

### Security
- mTLS for east-west; OAuth scopes per resource family; RBAC for complaint/enquiry writes.
- Structured auditing: subject, action, resource, outcome, `request_id`.

---

## Component Architecture

- **LiveKit Cloud SFU**: real-time audio; optional noise cancellation.
- **Agent Worker (`src/agent.py`)**:
  - LLM: Gemini; STT: Deepgram; TTS: Google; VAD: Silero; tuned turn-taking (`allow_interruptions=True`, sentence streaming to TTS, max tool steps=15).
  - Calls domain tools in `src/tools/*`, which will delegate to Adapter API.
- **Birla Adapter API**: normalizes internal DB/services; auth, transformation, caching, rate limiting.
- **Data sources**: KYC, QR/code scans, transfers, blocks, complaints/enquiries.
- **Observability**: LiveKit metrics + Adapter logs/traces; correlation via `X-Request-Id`.
- **Secrets**: LiveKit keys, LLM/STT/TTS keys, Adapter creds in secret manager.

### Call sequence per user turn
1. Audio via LiveKit → **STT transcript**.
2. LLM plans/tools → **Adapter API** calls.
3. Results consolidated → **TTS** → audio reply.

---

## Dependencies

### Current (from `pyproject.toml`)
- `livekit-agents[cartesia,deepgram,google,openai,sarvam,silero,turn-detector]`
- `livekit-plugins-noise-cancellation`
- `python-dotenv`, `av<16`
- Dev: `pytest`, `pytest-asyncio`, `ruff`

### New for integration
- `httpx` for Adapter HTTP calls; timeouts, connection pooling.
- `tenacity` (or similar) for retries with backoff & jitter.

### Environment variables
- LiveKit: `LIVEKIT_URL`, `LIVEKIT_API_KEY`, `LIVEKIT_API_SECRET`
- Vendors: `GOOGLE_API_KEY` or `GOOGLE_APPLICATION_CREDENTIALS`, `DEEPGRAM_API_KEY`, `CARTESIA_API_KEY` (if used)
- Adapter: `BIRLA_API_BASE_URL`, `BIRLA_API_CLIENT_ID/SECRET` (or HMAC key), optional `BIRLA_API_MTLS_CERT/KEY`

---

## Concurrency & Scalability (target: 40 concurrent calls)

### Capacity plan
- Start 2–3 Worker pods (2 vCPU, 2–4 GB RAM); autoscale to ~6 on CPU + active sessions.
- Media bandwidth per session ~20–40 kbps per direction (Opus); SFU bears the brunt.

### Quotas to confirm
- Gemini tokens/min & req/min; Deepgram STT concurrency; Google TTS synthesis limits.

### Resiliency & backpressure
- Exponential backoff + jitter on 429/5xx; **circuit breakers** per endpoint.
- Idempotent writes using `Idempotency-Key`.
- Timeouts per call ≤ 1.5 s; global turn budget ≤ 2.0 s p95.

### Performance levers
- Prewarm VAD and LLM; keep HTTP connections hot; cache hot reads at Adapter.
- Short replies first; sentence-by-sentence TTS streaming already enabled.

### Tests
- Ramp: 5 → 20 → 40 concurrent; verify p95s, zero dropped audio frames.
- Chaos: kill a Worker pod; verify seamless session continuity (<2 s audible impact).

---

## Tool ↔ Endpoint mapping

| Tool (current) | Adapter endpoint |
|---|---|
| `verify_phone_number`, `customer_lookup` | `GET /v1/customers?mobile=…` |
| `kyc_status_checker_tool` | `GET /v1/customers/{opusId}/kyc` |
| `code_history_tool` | `GET /v1/codes/history?opusId=…` or `?mobile=…` |
| `cash_transfer_history_tool` | `GET /v1/cash-transfers?opusPcId=…&limit=…` |
| `account_block_status_tool` | `GET /v1/accounts/{opusId}/block-status` |
| `create_complaint_tool` | `POST /v1/records/complaints` |
| `create_enquiry_tool` | `POST /v1/records/enquiries` |

---

## Assumptions & Open Items

- Adapter fronts internal systems (no direct DB access from Agent Workers).
- Staging mirrors CSV schemas; masking for test PII.
- Telephony scope (SIP/IVR) TBD.
- Data retention and redaction policy to be finalized.

---

## Next Steps for the Call

- Confirm auth model (OAuth2 vs HMAC + mTLS) and IP ranges.
- Approve v1 endpoint list and shapes (above) and pagination/filters.
- Provide sandbox creds + sample records for each flow.
- Align on SLAs/quotas for 40 concurrent calls and schedule the Week 4 pilot.


