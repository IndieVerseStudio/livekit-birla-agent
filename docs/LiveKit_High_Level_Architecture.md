## LiveKit + Agent – High‑Level Architecture & Networking

This document explains how LiveKit fits together for our voice agent: who connects to what, over which protocols, and how we scale to ~40 concurrent calls.

---

## Core components

- **LiveKit SFU (Selective Forwarding Unit)**: Real‑time media router. It receives audio/video from participants and forwards tracks to subscribers (no transcoding by default).
- **LiveKit Control Plane**: Issues tokens, manages rooms/participants, and coordinates signaling.
- **Client (Web/Mobile/Telephony)**: The user’s app (browser, iOS/Android, or SIP via LiveKit Telephony) that captures microphone audio and plays the agent’s audio.
- **Agent Worker (our Python process)**: Joins the same LiveKit room as a bot participant, subscribes to the user’s audio, runs STT/LLM/TTS, and publishes an audio reply track.
- **External AI services**: STT (Deepgram/Google), LLM (Gemini), TTS (Google/Cartesia/Sarvam).
- **Birla Adapter API (planned)**: REST façade over Birla internal systems, called by our agent tools.

---

## Connection model (signaling + media planes)

LiveKit uses two planes:
- **Signaling plane**: Secure WebSocket (WSS, TCP 443) to exchange room metadata, ICE candidates, and session control.
- **Media plane**: WebRTC using SRTP over UDP (preferred) for low‑latency audio; automatically falls back to TCP/TLS if UDP is blocked. NAT traversal via ICE with STUN/TURN.

### Join/token flow (browser/mobile)
```text
[Client App]
   | 1. Fetch JWT from our app backend (short‑lived, room-scoped)
   v
[App Backend]
   | 2. Mint LiveKit access token using API key/secret (server-side)
   v
[LiveKit Control Plane]
   | 3. Client connects via WSS, performs signaling
   | 4. ICE negotiation → SRTP media to SFU (UDP preferred)
   v
[LiveKit SFU]
   | 5. Forwards user audio to subscribers (Agent Worker)
```

### Join/stream flow (Agent Worker)
```text
[Agent Worker Process]
   | 1. Starts and joins room as a participant (bot)
   | 2. Subscribes to user audio track(s)
   | 3. Sends audio frames → STT (streaming API)
   | 4. Runs LLM → decides tool calls → Adapter API
   | 5. TTS generates response audio frames
   | 6. Publishes agent audio track to room
   v
[LiveKit SFU] → forwards to client subscribers
```

---

## What network connections exist?

- Client ↔ LiveKit Control Plane: WSS signaling (TLS 1.2+ over TCP 443).
- Client ↔ LiveKit SFU: WebRTC SRTP media (UDP, DTLS‑SRTP); fallback TCP/TLS when needed.
- Agent Worker ↔ LiveKit (signaling + media): server‑side participant connection to join/subscribe/publish tracks.
- Agent Worker ↔ STT: typically streaming WebSocket (bi‑directional) or gRPC over TLS.
- Agent Worker ↔ LLM/TTS: HTTPS or streaming APIs over TLS.
- Agent Worker ↔ Birla Adapter API: HTTPS (mTLS/IP allowlist recommended), JSON.

Ports/protocols (typical):
- Signaling: TCP 443 (WSS)
- Media: UDP (DTLS‑SRTP, ephemeral ports) with TCP/TLS 443 fallback
- Outbound to vendors: HTTPS 443 (and WS/WSS if streaming)

---

## Room and tracks – how audio moves

- A room contains participants (User, Agent). Each publishes zero or more tracks (e.g., mic audio, agent TTS audio).
- The SFU forwards tracks: the Agent subscribes to the user mic track; the User subscribes to the Agent’s TTS track.
- We do not need to implement mixing—LiveKit routes tracks efficiently.

```text
[User Mic Track] ──▶ (Publish) ──▶ [LiveKit SFU] ──▶ (Subscribe) ──▶ [Agent]
[Agent TTS Track] ─▶ (Publish) ──▶ [LiveKit SFU] ──▶ (Subscribe) ─▶ [User]
```

---

## End‑to‑end turn flow (one user utterance)

1) User speaks → mic audio frames to SFU → Agent subscribes.
2) Agent streams audio to STT → transcript events.
3) LLM plans/tools → Adapter API for data (KYC, codes, transfers, blocks, complaints).
4) Agent generates reply text → TTS streams audio.
5) Agent publishes TTS audio track → SFU → Client plays.

Latency budget targets (p95):
- STT partials < 300 ms; final < 800 ms
- LLM/tool roundtrip < 1200 ms
- TTS first audio < 400 ms; stream while speaking
- Overall turn p95 ≲ 2.0 s (already tuned in `AgentSession`)

---

## Concurrency & scaling to ~40 calls

What “40 concurrent” means:
- Up to 40 active sessions (rooms with a talking user and our agent) at the same time.

Scaling levers:
- Run multiple Agent Worker replicas (containers). Start with 2–3 pods (2 vCPU, 2–4 GB RAM), autoscale to ~6 based on CPU and active sessions.
- LiveKit SFU itself is horizontally scalable (Cloud or self‑hosted cluster).
- External vendors (STT/TTS/LLM) must have sufficient concurrency quotas.

Backpressure and resilience:
- Timeouts per tool call (≤ 1.5 s), exponential backoff with jitter on 429/5xx, circuit breakers per endpoint.
- Idempotency keys for complaint/enquiry writes.
- Keep HTTP pools hot; cache hot reads in the Adapter.

Operational tests:
- Ramp 5 → 20 → 40 sessions; verify p95 latencies and zero dropped audio frames.
- Chaos: terminate one Agent Worker; remaining sessions should continue; new sessions should be scheduled elsewhere.

Bandwidth/CPU expectations:
- Opus audio ~20–40 kbps per direction per participant. The SFU handles media fan‑out; Workers mainly do STT/LLM/TTS orchestration.

---

## Security model

- **Room access**: Clients join with short‑lived LiveKit JWTs minted by our backend using LiveKit API key/secret. Tokens scope: room, identity, permissions.
- **Transport security**: WSS signaling, DTLS‑SRTP for media, TLS for all egress.
- **Adapter API**: OAuth2 client‑credentials or HMAC, plus mTLS/IP allowlist. Structured audit with request IDs.
- **PII**: Minimize payloads, redact logs, enforce retention windows.

---

## Dev vs Prod

- Dev: run the Agent locally (`uv run python src/agent.py dev`), connect a web client or console; LiveKit Cloud project credentials in `.env.local`.
- Prod: containerized Agent Workers with autoscaling; LiveKit Cloud for SFU/rooms; secret manager for credentials; observability dashboards and alerts.

---

## Quick FAQ

- **How do users connect?** Frontend requests a JWT from our backend, then connects to LiveKit over WSS, negotiates WebRTC, and sends mic audio to the room.
- **How does the agent hear/speak?** The Agent Worker subscribes to the user mic track and publishes a TTS track back to the room.
- **What if UDP is blocked?** WebRTC falls back to TCP/TLS; TURN relays are used as needed.
- **Where does the business data come from?** From the Birla Adapter API; tools in `src/tools/*` will call it instead of CSVs.
- **How do we reach 40 concurrent?** Multiple Agent Worker replicas, LiveKit SFU capacity, and sufficient vendor quotas; plus backpressure/circuit breakers.

---

## Visual overview

```text
         +-------------------+            +---------------------+
         |  App Backend      |  (JWT)     |  Birla Adapter API  |
         |  (token minting)  |<---------->|  (REST, mTLS/RBAC)  |
         +---------+---------+            +----------+----------+
                   |                               ^
             (WSS join)                            |
                   v                               |
         +---------+----------+   SRTP (UDP/TCP)   |
         |   LiveKit SFU      |<-------------------+
         |  (rooms, routing)  |-------------------------+
         +----+-----------+---+                         |
              |           |                             |
     SRTP     |           | SRTP                        |
  (publish)   |           | (subscribe/publish)         |
              v           v                             |
      +-------+--+   +----+-----------------+           |
      |  Client  |   |  Agent Worker (Py)   |--- HTTPS -+
      | (browser)|   |  STT / LLM / TTS     |
      +----------+   +----------------------+
```


