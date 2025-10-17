# 🏗️ LiveKit-Birla Opus Integration - Architecture Documentation

> **Comprehensive architecture documentation for the LiveKit AI voice agent system integrated with Birla Opus customer service operations.**

---

## 📚 Documentation Structure

```
docs/
├── README.md (You are here)
├── ARCHITECTURE_SUMMARY.md          ← Start Here - Quick Overview
├── Architecture_Overview.md          ← Master Index
├── Component_Architecture.md         ← Detailed Technical Specs
├── High_Level_Architecture.mmd       ← Executive Diagram
├── Component_Architecture.mmd        ← Detailed System Diagram
├── Data_Flow_Architecture.mmd        ← Sequence Flows
├── API_Gateway_Architecture.mmd      ← API Gateway Deep Dive
└── WHIMSICAL_IMPORT_GUIDE.md        ← How to Use Whimsical
```

---

## 🚀 Quick Start

### For First-Time Readers
1. **Read**: [`ARCHITECTURE_SUMMARY.md`](./ARCHITECTURE_SUMMARY.md) - 10 min overview
2. **Review**: [`High_Level_Architecture.mmd`](./High_Level_Architecture.mmd) - Visual diagram
3. **Import**: Use [`WHIMSICAL_IMPORT_GUIDE.md`](./WHIMSICAL_IMPORT_GUIDE.md) to create presentation

### For Technical Teams
1. **Study**: [`Component_Architecture.md`](./Component_Architecture.md) - Full technical spec
2. **Examine**: [`Component_Architecture.mmd`](./Component_Architecture.mmd) - Detailed diagram
3. **Understand**: [`Data_Flow_Architecture.mmd`](./Data_Flow_Architecture.mmd) - Request flows

### For Backend Developers
1. **Focus on**: [`API_Gateway_Architecture.mmd`](./API_Gateway_Architecture.mmd)
2. **Reference**: [`Component_Architecture.md`](./Component_Architecture.md) - API Gateway section
3. **Implement**: Using FastAPI on GCP Compute Engine

### For DevOps Engineers
1. **Review**: [`Component_Architecture.md`](./Component_Architecture.md) - Infrastructure requirements
2. **Plan**: Terraform configurations for GCP resources
3. **Set up**: Monitoring, logging, and auto-scaling

---

## 🎯 System Overview

### What We're Building
A **scalable AI-powered voice agent system** that:
- Handles **40+ concurrent phone calls**
- Integrates with **Birla Opus, Salesforce, and Propex APIs**
- Provides **seamless call transfer** to human agents
- Runs on **GCP infrastructure** with auto-scaling
- Maintains **complete audit trail** (audio + transcripts)

### Key Features
- ✅ Auto-scaling from 1-20 VMs based on load
- ✅ Load balancing across agent instances
- ✅ Unified API Gateway for external integrations
- ✅ Redis caching for performance
- ✅ Real-time monitoring and alerting
- ✅ 7-year audio retention for compliance
- ✅ IVR integration for phone access
- ✅ Human agent transfer with context

---

## 📊 Architecture Layers

```
┌────────────────────────────────────────────┐
│           User Layer                       │
│  Customers calling via phone               │
└────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────┐
│         Telephony Layer                    │
│  IVR Provider (Birla's existing system)    │
└────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────┐
│          Edge Layer                        │
│  GCP HTTP(S) Load Balancer                 │
└────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────┐
│       Application Layer                    │
│  LiveKit Agent VMs (auto-scaled 1-20)      │
│  Each VM: 2 vCPU, 8GB RAM, 2-4 workers     │
└────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────┐
│       Integration Layer                    │
│  Unified API Gateway (FastAPI)             │
└────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────┐
│        External APIs                       │
│  Birla Opus | Salesforce | Propex          │
└────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────┐
│          Data Layer                        │
│  PostgreSQL | Redis | Cloud Storage        │
└────────────────────────────────────────────┘
                    ↓
┌────────────────────────────────────────────┐
│       Observability Layer                  │
│  Cloud Monitoring | Cloud Logging          │
└────────────────────────────────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Technology |
|-------|-----------|
| **Compute** | GCP Compute Engine (E2 instances) |
| **Load Balancing** | GCP HTTP(S) Load Balancer |
| **Auto-Scaling** | Managed Instance Groups |
| **Database** | Cloud SQL (PostgreSQL) with HA |
| **Cache** | Cloud Memorystore (Redis) |
| **Storage** | Cloud Storage (Multi-regional) |
| **API Gateway** | FastAPI on Compute Engine |
| **Agent Runtime** | Python 3.11+ with LiveKit SDK |
| **Monitoring** | Cloud Monitoring + Cloud Logging |
| **Secrets** | Secret Manager |
| **IaC** | Terraform |
| **CI/CD** | Cloud Build / GitHub Actions |

---

## 📈 Scalability Model

| Metric | Value |
|--------|-------|
| **Calls per VM** | 2-4 concurrent |
| **Target Capacity** | 40+ concurrent calls |
| **Min Instances** | 1 VM |
| **Max Instances** | 20 VMs |
| **Scale-Up Trigger** | CPU > 70% for 5 min |
| **Scale-Down Trigger** | CPU < 30% for 5 min |
| **Health Check Interval** | 10 seconds |

---

## 💰 Cost Estimate

| Component | Monthly Cost |
|-----------|--------------|
| Compute (5 VMs avg) | ~$180 |
| Cloud SQL (HA) | ~$150 |
| Redis Cache | ~$50 |
| Storage (1TB) | ~$20 |
| Load Balancer | ~$20 |
| Logging | ~$25 |
| Network | ~$50 |
| **Total** | **~$495-600/month** |

*Plus external API costs (Birla, Salesforce, Propex)*

---

## 🎨 Viewing Diagrams

### Option 1: Whimsical (Recommended for Presentations)
```bash
1. Go to https://whimsical.com/
2. Create new Flowchart
3. Import from Mermaid
4. Copy/paste .mmd file contents
5. Customize and export
```

See [`WHIMSICAL_IMPORT_GUIDE.md`](./WHIMSICAL_IMPORT_GUIDE.md) for detailed instructions.

### Option 2: Mermaid Live Editor
```bash
1. Go to https://mermaid.live/
2. Paste .mmd file contents
3. Export as PNG/SVG
```

### Option 3: VS Code
```bash
1. Install "Markdown Preview Mermaid Support" extension
2. Open .mmd files
3. Preview with Ctrl+Shift+V
```

### Option 4: GitHub/GitLab
- Both render Mermaid natively in Markdown

---

## 📋 Documentation Map

### 🌟 Start Here
**[ARCHITECTURE_SUMMARY.md](./ARCHITECTURE_SUMMARY.md)**
- Executive summary
- Quick overview of all documents
- What we've created
- Next steps for each team

### 📖 Master Index
**[Architecture_Overview.md](./Architecture_Overview.md)**
- Document directory
- Key architectural decisions
- System capabilities
- Integration points
- Performance targets
- Team responsibilities

### 🔍 Technical Deep Dive
**[Component_Architecture.md](./Component_Architecture.md)**
- 50+ page technical specification
- All 8 system layers in detail
- Technology stack with specs
- Deployment phases
- Security & compliance
- Cost breakdown
- Risk mitigation

### 🎨 Visual Diagrams

**[High_Level_Architecture.mmd](./High_Level_Architecture.mmd)**
- Executive-level diagram
- Simplified view
- 8 major layers
- Best for presentations

**[Component_Architecture.mmd](./Component_Architecture.mmd)**
- Detailed component diagram
- All connections
- Auto-scaling flows
- Technical deep-dive

**[Data_Flow_Architecture.mmd](./Data_Flow_Architecture.mmd)**
- Sequence diagrams
- 5 flow scenarios:
  - Normal call flow
  - Multi-API call flow
  - Call transfer flow
  - Error handling flow
  - Auto-scaling flow

**[API_Gateway_Architecture.mmd](./API_Gateway_Architecture.mmd)**
- API Gateway internals
- Request processing
- Service layer
- External adapters
- Error handling

### 🎓 How-To Guide
**[WHIMSICAL_IMPORT_GUIDE.md](./WHIMSICAL_IMPORT_GUIDE.md)**
- Step-by-step Whimsical import
- Customization tips
- Export options
- Troubleshooting

---

## 🚦 Deployment Timeline

### Phase 1: MVP (Weeks 1-4)
- Single VM deployment
- Basic API Gateway
- Core tools
- Cloud SQL setup
- Audio storage

### Phase 2: Production (Weeks 5-8)
- Load balancing
- Auto-scaling
- IVR integration
- Human transfer
- Full monitoring

### Phase 3: Optimization (Weeks 9-12)
- Performance tuning
- Caching optimization
- Advanced analytics
- Load testing
- Team training

---

## 🔐 Security Highlights

- ✅ VPC with private subnets
- ✅ Cloud Firewall rules
- ✅ TLS 1.3 encryption
- ✅ Data encryption at rest
- ✅ Secret Manager for credentials
- ✅ API key authentication
- ✅ OAuth 2.0 for Salesforce
- ✅ IP whitelisting
- ✅ Audit logging

---

## 📞 Key Integrations

### External APIs
1. **Birla Opus API**
   - Customer data
   - Account management
   - Authentication: API Key + IP whitelist

2. **Salesforce API**
   - CRM operations
   - Case management
   - Authentication: OAuth 2.0

3. **Propex API**
   - Coupon validation
   - Product verification
   - Authentication: API Key

### IVR Provider (Birla's existing)
- Call routing
- Human agent transfer
- Queue management
- Integration: SIP/WebRTC

---

## ✅ Success Criteria

- ✅ Handle 40+ concurrent calls
- ✅ < 2 second first response time
- ✅ > 95% call success rate
- ✅ Auto-scaling without manual intervention
- ✅ Complete audit trail
- ✅ Seamless human agent transfer
- ✅ Cost-effective (~$600/month)

---

## 📝 Next Steps by Team

### Development Team
1. Review technical documentation
2. Set up local environment
3. Implement Phase 1 components
4. API Gateway development

### DevOps Team
1. GCP project setup
2. Terraform configurations
3. Monitoring dashboards
4. CI/CD pipeline

### Business Team
1. Review architecture overview
2. Create Whimsical diagrams
3. Coordinate with Birla:
   - API access
   - IVR integration
   - IP whitelisting
4. Define KPIs

---

## 🆘 Need Help?

### Questions About Architecture
- Review [`Component_Architecture.md`](./Component_Architecture.md) for technical details
- Check [`Architecture_Overview.md`](./Architecture_Overview.md) for key decisions

### Questions About Diagrams
- See [`WHIMSICAL_IMPORT_GUIDE.md`](./WHIMSICAL_IMPORT_GUIDE.md)
- Try [Mermaid Live Editor](https://mermaid.live/)

### Questions About Implementation
- Review [`Data_Flow_Architecture.mmd`](./Data_Flow_Architecture.mmd) for flows
- Check [`API_Gateway_Architecture.mmd`](./API_Gateway_Architecture.mmd) for API design

---

## 📊 Document Status

| Document | Status | Last Updated |
|----------|--------|--------------|
| All Documents | ✅ Complete | Oct 16, 2025 |
| Architecture Review | ⏳ Pending | - |
| Stakeholder Approval | ⏳ Pending | - |
| Implementation Start | ⏳ Planned | Week 1 |

---

## 🎯 Ready to Present

You now have:
- ✅ Complete technical documentation
- ✅ Visual architecture diagrams (4 different views)
- ✅ Executive summary for stakeholders
- ✅ Implementation guide for teams
- ✅ Cost and timeline estimates
- ✅ Security and compliance documentation

---

**Architecture Version**: 1.0  
**Created**: October 16, 2025  
**Project**: LiveKit-Birla Opus Voice AI Integration  
**Status**: Ready for Review and Implementation

---

*For updates or questions, refer to the project repository or contact the architecture team.*



