# LiveKit-Birla Opus Integration - Architecture Overview

## Document Purpose

This document serves as the master index for the LiveKit-Birla Opus voice AI integration architecture. It provides a high-level summary and references to detailed architectural documentation.

---

## Project Summary

**Objective**: Build a scalable AI-powered voice agent system integrated with Birla Opus's customer service operations to handle 40+ concurrent phone calls with capabilities for human agent transfer.

**Technology Stack**: LiveKit AI agents, GCP infrastructure, Python, FastAPI

**Timeline**: 12-week phased deployment

---

## Architecture Documents

### 1. **Component Architecture** 
📄 [`Component_Architecture.md`](./Component_Architecture.md)

**Comprehensive technical documentation covering**:
- All system components in detail
- Technology stack specifications
- Deployment configurations
- Security considerations
- Scalability strategies
- Cost optimization
- Disaster recovery
- Compliance & audit requirements

**Best for**: Technical teams, infrastructure engineers, security review

---

### 2. **High-Level Architecture Diagram**
📊 [`High_Level_Architecture.mmd`](./High_Level_Architecture.mmd)

**Simplified architecture showing**:
- Major system layers (Edge, Application, Data, Security)
- Component relationships
- Data flow at a glance
- GCP services layout
- External integrations

**Best for**: Executive presentations, stakeholder reviews, quick overview

**View in**: Whimsical, Mermaid Live Editor, or any Mermaid-compatible tool

---

### 3. **Detailed Component Architecture**
📊 [`Component_Architecture.mmd`](./Component_Architecture.mmd)

**Complete component-level diagram showing**:
- Every system component
- All connections and dependencies
- Load balancing and auto-scaling
- Monitoring and logging flows
- CI/CD pipeline
- Security boundaries

**Best for**: Development teams, DevOps engineers, system architects

**View in**: Whimsical, Mermaid Live Editor, or any Mermaid-compatible tool

---

### 4. **Data Flow Architecture**
📊 [`Data_Flow_Architecture.mmd`](./Data_Flow_Architecture.mmd)

**Sequence diagrams showing**:
- Normal call flow (customer query resolution)
- Multi-API call flow (complex queries)
- Call transfer flow (escalation to human)
- Error handling flow (system failures)
- Auto-scaling trigger flow

**Best for**: Understanding request/response flows, debugging, optimization

**View in**: Mermaid Live Editor (sequence diagrams)

---

### 5. **API Gateway Architecture**
📊 [`API_Gateway_Architecture.mmd`](./API_Gateway_Architecture.mmd)

**Detailed API Gateway internals showing**:
- Request processing layers
- Service-oriented architecture
- External API adapters
- Caching strategies
- Error handling and retry logic
- Circuit breaker patterns
- Observability integration

**Best for**: Backend developers, API integration teams, performance engineers

**View in**: Whimsical, Mermaid Live Editor

---

## Key Architectural Decisions

### 1. **Compute Strategy**
- **Platform**: GCP Compute Engine (not containerized orchestration like GKE initially)
- **Instance Type**: E2 instances (2 vCPU, 8GB RAM)
- **Scaling**: Managed Instance Groups with auto-scaling
- **Rationale**: Simpler operations, lower overhead, sufficient for 40 concurrent calls

### 2. **Database Selection**
- **Primary DB**: Cloud SQL (PostgreSQL)
- **Caching**: Cloud Memorystore (Redis)
- **Storage**: Cloud Storage (Multi-regional)
- **Rationale**: Managed services, high availability, automatic backups

### 3. **API Gateway Design**
- **Pattern**: Unified API Gateway (BFF - Backend for Frontend)
- **Technology**: FastAPI on Compute Engine
- **Rationale**: Single point of integration, request aggregation, response caching

### 4. **Telephony Integration**
- **Method**: SIP/WebRTC bridge with Birla's existing IVR provider
- **Transfer**: Queue-based handoff to human agents
- **Context**: Full conversation context pushed to Salesforce CRM

### 5. **Monitoring Strategy**
- **Metrics**: Cloud Monitoring with custom metrics
- **Logging**: Cloud Logging with structured logs
- **Alerting**: Alert policies for critical thresholds
- **Rationale**: GCP-native tools, integrated dashboard, cost-effective

---

## System Capabilities

### ✅ Functional Capabilities
- [x] Handle 40+ concurrent voice calls
- [x] Intent classification and query routing
- [x] Multi-source data aggregation (Birla, Salesforce, Propex)
- [x] Call transfer to human agents with context
- [x] Audio recording and transcription storage
- [x] Real-time caching for performance
- [x] Graceful error handling and fallbacks

### ✅ Non-Functional Capabilities
- [x] Auto-scaling based on load (1-20 VMs)
- [x] High availability (multi-zone deployment)
- [x] Security (VPC, firewall, encryption)
- [x] Observability (metrics, logs, traces)
- [x] Disaster recovery (automated backups)
- [x] Compliance (7-year retention, audit logs)

---

## Integration Points

### External Systems

| System | Purpose | Integration Method | Authentication |
|--------|---------|-------------------|----------------|
| **Birla Opus API** | Customer data, accounts, loyalty | REST API | API Key, Whitelisted IP |
| **Salesforce** | CRM, case management, history | REST API (SOQL) | OAuth 2.0 |
| **Propex** | Coupon validation, redemption | REST API | API Key |
| **IVR Provider** | Call routing, transfer | SIP/WebRTC | TBD (Birla's provider) |

### Internal Services

| Service | Technology | Purpose |
|---------|-----------|---------|
| **LiveKit Agents** | Python + LiveKit SDK | Voice AI processing |
| **API Gateway** | FastAPI | Unified API integration |
| **Database** | PostgreSQL | Persistent storage |
| **Cache** | Redis | Performance optimization |
| **Storage** | Cloud Storage | Audio and transcripts |

---

## Data Flow Summary

### 1. Incoming Call
```
Customer → IVR → Load Balancer → LiveKit Agent VM
```

### 2. AI Processing
```
Speech → STT → Intent Classification → Tool Execution
```

### 3. Data Retrieval
```
Tool → API Gateway → Cache/External APIs → Response
```

### 4. Response Generation
```
Tool Result → Natural Language → TTS → Customer
```

### 5. Logging
```
Interaction → Cloud SQL + Cloud Storage + Monitoring
```

### 6. Call Transfer (if needed)
```
Agent → IVR (with context) → Human Agent Queue
```

---

## Scalability Model

### Capacity Planning

| Metric | Value | Notes |
|--------|-------|-------|
| **Concurrent calls per VM** | 2-4 calls | Conservative estimate |
| **Target concurrent calls** | 40+ calls | Business requirement |
| **Minimum VMs** | 1 instance | Cost optimization |
| **Maximum VMs** | 20 instances | Headroom for peaks |
| **Auto-scale trigger** | CPU > 70% | 5-minute window |
| **Scale-down trigger** | CPU < 30% | 5-minute window |

### Performance Targets

| Metric | Target | Measurement |
|--------|--------|-------------|
| **Call connection time** | < 3 seconds | Load balancer to agent |
| **First response latency** | < 2 seconds | Greeting message |
| **API response time** | < 500ms | 95th percentile |
| **Cache hit rate** | > 70% | Frequent queries |
| **Call success rate** | > 95% | Resolved or transferred |
| **System uptime** | > 99.5% | Monthly average |

---

## Security Considerations

### Network Security
- ✅ VPC with private subnets
- ✅ Cloud Firewall rules (whitelist-based)
- ✅ Cloud NAT for outbound traffic
- ✅ SSL/TLS for all communications

### Data Security
- ✅ Encryption at rest (Cloud SQL, Cloud Storage)
- ✅ Encryption in transit (TLS 1.3)
- ✅ PII encryption in audio recordings
- ✅ Secret Manager for credentials

### Access Control
- ✅ API key authentication for agents
- ✅ OAuth 2.0 for external APIs
- ✅ Role-based access control (RBAC)
- ✅ Audit logging for all access

---

## Monitoring Dashboard (Recommended Metrics)

### Real-Time Metrics
- Active concurrent calls
- Calls per VM instance
- Average call duration
- Call success/failure rate
- API latency (p50, p95, p99)
- Cache hit rate
- Error rate by service

### Resource Metrics
- VM CPU utilization
- VM memory usage
- Database connections
- Storage usage
- Network throughput

### Business Metrics
- Calls handled by AI vs transferred
- Average resolution time
- Intent classification accuracy
- Customer satisfaction (if integrated)
- Peak concurrent calls per hour

---

## Cost Estimation (Monthly)

| Component | Specification | Est. Cost (USD) |
|-----------|--------------|-----------------|
| **Compute Engine** | 5 E2 instances (avg) 24/7 | ~$180 |
| **Cloud SQL** | PostgreSQL, High Availability | ~$150 |
| **Cloud Memorystore** | Redis, 1GB | ~$50 |
| **Cloud Storage** | 1TB (audio + transcripts) | ~$20 |
| **Load Balancer** | Standard tier | ~$20 |
| **Cloud Logging** | 50GB/month | ~$25 |
| **Cloud Monitoring** | Standard metrics | Included |
| **Network Egress** | 500GB/month | ~$50 |
| **LiveKit Cloud** | If using LiveKit Cloud (optional) | Variable |
| **External API Costs** | Birla, Salesforce, Propex | TBD |
| **Total (Infrastructure)** | | **~$495-600/month** |

*Note: Costs scale with usage. Auto-scaling down during off-peak hours reduces costs.*

---

## Deployment Phases

### Phase 1: MVP (Weeks 1-4)
- ✅ Single VM deployment
- ✅ Basic API Gateway implementation
- ✅ Core tools (customer lookup, code validation)
- ✅ Cloud SQL setup
- ✅ Audio storage
- ✅ Basic monitoring

### Phase 2: Production Ready (Weeks 5-8)
- ✅ Load balancing configuration
- ✅ Auto-scaling setup
- ✅ IVR integration
- ✅ Human agent transfer
- ✅ Comprehensive monitoring
- ✅ Alert policies

### Phase 3: Optimization (Weeks 9-12)
- ✅ Performance tuning
- ✅ Caching layer optimization
- ✅ Advanced analytics
- ✅ Cost optimization
- ✅ Documentation and training
- ✅ Load testing and validation

---

## Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| **External API downtime** | High | Circuit breaker, retry logic, fallback responses, cache |
| **VM instance failure** | Medium | Auto-healing, health checks, multi-zone deployment |
| **Database failure** | High | High availability configuration, automated backups |
| **Concurrent call spike** | Medium | Auto-scaling with headroom, queue management |
| **IVR integration issues** | High | Thorough testing, fallback to voice message, monitoring |
| **Data privacy breach** | Critical | Encryption, access controls, audit logs, compliance |

---

## Next Steps

### For Development Team
1. Review [`Component_Architecture.md`](./Component_Architecture.md) for technical details
2. Study [`API_Gateway_Architecture.mmd`](./API_Gateway_Architecture.mmd) for API design
3. Implement Phase 1 components
4. Set up local development environment

### For DevOps Team
1. Provision GCP infrastructure using Terraform
2. Configure load balancing and auto-scaling
3. Set up monitoring dashboards
4. Implement CI/CD pipeline

### For Business Team
1. Review [`High_Level_Architecture.mmd`](./High_Level_Architecture.mmd)
2. Coordinate with Birla for API access and IVR integration
3. Define KPIs and success metrics
4. Plan user acceptance testing

---

## Viewing Mermaid Diagrams

### Option 1: Whimsical (Recommended)
1. Go to [Whimsical](https://whimsical.com/)
2. Create new diagram → Import from Mermaid
3. Copy contents of `.mmd` files
4. Edit and collaborate

### Option 2: Mermaid Live Editor
1. Go to [Mermaid Live](https://mermaid.live/)
2. Paste `.mmd` file contents
3. View and export as PNG/SVG

### Option 3: VS Code Extension
1. Install "Markdown Preview Mermaid Support" extension
2. Open `.mmd` files in VS Code
3. Preview with `Ctrl+Shift+V`

### Option 4: GitHub/GitLab
- Both natively render Mermaid diagrams in Markdown files
- Embed in README or documentation

---

## Document Maintenance

| Document | Owner | Update Frequency |
|----------|-------|------------------|
| Component Architecture | Solutions Architect | As needed (major changes) |
| Architecture Diagrams | DevOps Lead | Weekly during development |
| Data Flow Diagrams | Backend Lead | After API changes |
| This Overview | Tech Lead | Monthly or after milestones |

---

## Contact & Support

For questions or clarifications about this architecture:
- **Technical Architecture**: Solutions Architect
- **Infrastructure**: DevOps Team
- **API Integration**: Backend Team
- **Security**: Security Team

---

**Document Version**: 1.0  
**Created**: October 16, 2025  
**Last Updated**: October 16, 2025  
**Status**: Initial Draft - Pending Review



