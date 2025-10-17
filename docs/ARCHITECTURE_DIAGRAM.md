# LiveKit-Birla Opus Component Architecture

## Overview

This document explains the **Architecture.mmd** diagram - the single, professional component architecture for the LiveKit-Birla Opus voice AI integration.

---

## 🎨 Design Principles

### Professional Color Scheme
- **Google Cloud Blue** (#1a73e8): All GCP services and infrastructure
- **Dark Gray** (#5f6368): External services and telephony provider
- **Light Gray** (#f8f9fa): Individual components

### Clean & Readable
- No emojis, only text labels
- Professional sans-serif font (Inter)
- Clear boundary labels
- Numbered flow (1-7 steps)
- Not too complex, not too simple

---

## 📊 Architecture Components

### 1. Telephony Provider (Birla's Existing IVR)
```
- IVR System (SIP/WebRTC Bridge)
- Human Agent Queue
```
**Purpose**: Handle incoming phone calls and route to AI or human agents

---

### 2. Google Cloud Platform

#### Load Balancer
```
- Cloud Load Balancer
- HTTPS + WebSocket support
- Health checks
```
**Purpose**: Distribute incoming connections across VM instances

#### Compute Engine
```
- LiveKit AI Agent VMs
- Instance Type: E2 (2vCPU, 8GB RAM)
- Auto-Scale: 1-20 instances
- Capacity: 40+ concurrent calls
```
**Purpose**: Run AI voice agents with auto-scaling

#### API Gateway
```
- Unified API Gateway
- Technology: FastAPI
- Request Aggregation
- Response Caching
```
**Purpose**: Single entry point for all external API calls

#### Data & Storage
```
- Cloud SQL (PostgreSQL with HA)
- Memorystore (Redis, TTL: 5-15min)
- Cloud Storage (Audio + Transcripts, 7-year retention)
```
**Purpose**: Store call data, cache responses, archive audio

#### Monitoring
```
- Cloud Monitoring
- Metrics collection
- Auto-scaling triggers
```
**Purpose**: Track system health and trigger scaling

#### Security
```
- VPC Network
- Secret Manager
```
**Purpose**: Protect infrastructure and manage credentials

---

### 3. External Services

```
- Birla Opus API (Customer Database)
  Auth: API Key + IP Whitelist
  
- Salesforce CRM (Case Management)
  Auth: OAuth 2.0
  
- Propex API (Coupon Validation)
  Auth: API Key
```
**Purpose**: Fetch customer data, manage cases, validate codes

---

## 🔄 Call Flow

### Main Flow (Steps 1-5)
```
1. Customer → Phone Call → IVR System
2. IVR System → Route → Load Balancer
3. Load Balancer → Distribute → LiveKit AI Agent VM
4. AI Agent → API Calls → API Gateway
5. API Gateway → Fetch Data → External APIs (Birla/Salesforce/Propex)
```

### Data Operations
```
- API Gateway ↔ Redis (Cache check)
- AI Agent → Cloud SQL (Log interactions)
- AI Agent → Cloud Storage (Store audio recordings)
- AI Agent → Cloud Monitoring (Send metrics)
```

### Transfer Flow (Steps 6-7)
```
6. AI Agent → Transfer + Context → IVR System
7. IVR System → Queue → Human Agents
```

### Auto-Scaling
```
Cloud Monitoring → Scale Trigger → Add/Remove VMs
```

### Security
```
VPC Network → Protects → AI Agents & API Gateway
Secret Manager → Credentials → API Gateway
```

---

## 🖥️ Viewing the Diagram

### Option 1: Mermaid Live Editor (Quick Preview)
```
1. Go to https://mermaid.live/
2. Open docs/Architecture.mmd
3. Copy entire file content
4. Paste into Mermaid Live Editor
5. View rendered diagram
```

### Option 2: VS Code (For Development)
```
1. Install extension: "Markdown Preview Mermaid Support"
2. Open Architecture.mmd in VS Code
3. Right-click → "Open Preview"
4. View side-by-side
```

### Option 3: Whimsical (For Presentations)
```
1. Go to https://whimsical.com/
2. Create New → Flowchart
3. Look for "Import" or paste content
4. Customize colors/layout
5. Add company logo
6. Export as PNG/PDF
```

### Option 4: Export as Image
```
From Mermaid Live:
1. Click "Actions"
2. Select "PNG" or "SVG"
3. Download
4. Use in presentations/documents
```

---

## 🎯 Key Features

### Scalability
- **Auto-scaling**: 1-20 VM instances based on load
- **Capacity**: 40+ concurrent calls
- **Health checks**: Every 10 seconds
- **Scale trigger**: CPU > 70%

### Performance
- **Redis caching**: 5-15 minute TTL for API responses
- **Load balancing**: Even distribution across VMs
- **High availability**: HA configuration for PostgreSQL

### Security
- **VPC Network**: Private subnets for all infrastructure
- **Secret Manager**: Secure credential storage
- **API Authentication**: 
  - Birla: API Key + IP Whitelist
  - Salesforce: OAuth 2.0
  - Propex: API Key

### Data Retention
- **Audio recordings**: 7 years (compliance)
- **Call logs**: PostgreSQL with automated backups
- **Cache**: 5-15 minutes (performance)

---

## 💰 Cost Estimate (Monthly)

| Component | Est. Cost |
|-----------|-----------|
| Compute Engine (5 VMs avg) | ~$180 |
| Cloud SQL (PostgreSQL HA) | ~$150 |
| Memorystore (Redis) | ~$50 |
| Cloud Storage (1TB) | ~$20 |
| Load Balancer | ~$20 |
| Monitoring & Logging | ~$25 |
| Network | ~$50 |
| **Total Infrastructure** | **~$495-600/month** |

*Plus external API costs (Birla, Salesforce, Propex)*

---

## 🚀 Deployment Timeline

### Phase 1: MVP (Weeks 1-4)
- Single VM deployment
- Basic API Gateway
- Core integrations
- Cloud SQL + Storage

### Phase 2: Production (Weeks 5-8)
- Load balancing
- Auto-scaling
- IVR integration
- Full monitoring

### Phase 3: Optimization (Weeks 9-12)
- Performance tuning
- Redis caching
- Load testing
- Team training

---

## 📝 Customization Tips

### For Whimsical
1. Import the Architecture.mmd file
2. Adjust layout if needed (keep it clean)
3. Add company logo in corner
4. Match colors to brand (optional, keep professional)
5. Export high-resolution PNG for presentations

### For Documentation
1. Keep Architecture.mmd in version control
2. Export PNG/SVG for wiki or docs
3. Update diagram when architecture changes
4. Keep this guide in sync with diagram

### For Presentations
1. Start with the diagram as overview
2. Zoom into specific areas for details
3. Use numbered flow to explain call path
4. Highlight auto-scaling capability
5. Show security boundaries

---

## ✅ Quality Checklist

- [x] Professional color scheme (Blue + Gray)
- [x] No emojis, clean text labels
- [x] Clear boundaries (GCP, Telephony, External)
- [x] Readable text (good contrast)
- [x] Not too complex (15 components)
- [x] Not too simple (shows all key parts)
- [x] Numbered flow (easy to follow)
- [x] Technical details included (VM specs, auth methods)
- [x] Proper grouping (Compute, Gateway, Data, Security)

---

## 📚 Related Documentation

| Document | Purpose |
|----------|---------|
| **Architecture.mmd** | The visual diagram (this one!) |
| **Component_Architecture.md** | Detailed written specifications |
| **Architecture_Overview.md** | Complete system overview |
| **ARCHITECTURE_SUMMARY.md** | Executive summary |
| **Data_Flow_Architecture.mmd** | Sequence diagrams for call flows |

---

## 🔄 Updating the Diagram

When architecture changes:

1. Edit `Architecture.mmd` file
2. Preview in Mermaid Live Editor
3. Update this guide if needed
4. Update Component_Architecture.md
5. Re-export for presentations
6. Commit to version control

---

## 💡 Pro Tips

1. **Keep It Clean**: Resist adding too many components
2. **Professional Colors**: Stick to the 3-color scheme
3. **Version Control**: Always keep .mmd source in git
4. **Export Backup**: Keep PNG backup for presentations
5. **Print Quality**: Export at 300 DPI if printing

---

## 🎯 Success Criteria

This diagram is successful because:
- ✅ Understood by both technical and non-technical audiences
- ✅ Shows all critical components without clutter
- ✅ Professional appearance for client presentations
- ✅ Clear boundaries between systems
- ✅ Numbered flow is easy to explain
- ✅ Can be customized without breaking layout

---

**File**: `docs/Architecture.mmd`  
**Version**: 2.0 (Professional)  
**Updated**: October 16, 2025  
**Status**: Production-Ready


