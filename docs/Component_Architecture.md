# LiveKit-Birla Opus Component Architecture

## Overview

This document outlines the component architecture for integrating LiveKit voice AI agents with Birla Opus's customer service infrastructure. The system is designed to handle concurrent voice calls with AI agents, with capabilities for call transfer to human agents and comprehensive logging.

## Architecture Goals

- **Scalability**: Support 40+ concurrent calls through horizontal scaling
- **Reliability**: Ensure high availability with load balancing
- **Integration**: Seamless connection with Birla Opus APIs, Salesforce, and Propex
- **Telephony**: Direct phone call access via IVR provider
- **Monitoring**: Complete audit trail with audio logs and transcriptions
- **Call Transfer**: Smooth handoff to human agents when needed

## System Components

### 1. User Access Layer

#### 1.1 Telephony Interface
- **IVR Provider Integration** (Birla's existing provider)
  - Handles incoming telephone calls
  - Routes calls to LiveKit service
  - Manages call queue and routing
  - Provides call transfer capabilities to human agents
  - Uses SIP/WebRTC protocol bridge

### 2. Compute Layer (GCP)

#### 2.1 Load Balancer
- **GCP Load Balancer**
  - Distributes incoming connections across VM instances
  - Health checks for VM instances
  - SSL/TLS termination
  - WebSocket support for LiveKit connections

#### 2.2 LiveKit Agent VMs
- **Initial Configuration**: E2 instances (2 vCPU, 8GB RAM)
- **Managed Instance Group** for auto-scaling
  - Minimum instances: 1
  - Maximum instances: Configurable based on load (e.g., 10)
  - Auto-scaling based on CPU utilization (target: 70%)
  - Each VM runs 2-4 agent workers

**Per VM Components**:
- LiveKit Server Runtime
- Python Agent Workers (2-4 per VM)
  - Intent Classification
  - Tool execution (customer lookup, code verification, etc.)
  - Conversation management
  - STT/TTS processing

#### 2.3 Auto-Scaling Configuration
- **Scaling Metrics**:
  - CPU utilization > 70%: Scale up
  - Active call count per VM > 3: Scale up
  - CPU utilization < 30% for 5 mins: Scale down
- **Health Checks**:
  - HTTP endpoint on each VM
  - Check every 10 seconds
  - Unhealthy threshold: 2 consecutive failures

### 3. API Gateway Layer

#### 3.1 Unified API Gateway (GCP VM)
- **Purpose**: Single entry point for all external API calls from LiveKit agents
- **Technology**: FastAPI/Flask on Compute Engine VM
- **Features**:
  - Request aggregation (parallel API calls)
  - Response transformation
  - Caching layer for frequent queries
  - Rate limiting
  - API key management
  - Request/response logging

**Example Routes**:
- `/api/customer/lookup` - Fetch customer data
- `/api/customer/kyc-status` - Check KYC/Aadhaar status
- `/api/codes/validate` - Validate QR/coupon codes
- `/api/codes/history` - Get code scan history
- `/api/points/balance` - Check loyalty points
- `/api/complaints/create` - Register complaints
- `/api/tds/inquiry` - TDS-related queries

#### 3.2 External API Integrations

**Birla Opus API**
- Customer database access
- User profile management
- Account status checks
- Authentication: API keys/tokens
- Whitelisted API Gateway VM IP

**Salesforce API**
- CRM data access
- Case management
- Customer interaction history
- Authentication: OAuth 2.0
- API limits management

**Propex API**
- Coupon code validation
- Product verification
- Redemption processing
- Authentication: API keys

### 4. Data Storage Layer

#### 4.1 Primary Database
- **Cloud SQL (PostgreSQL)**
  - Customer interaction logs
  - Call metadata (duration, intent, resolution status)
  - Agent performance metrics
  - Cache data for frequent queries
  - High availability configuration
  - Automated backups (daily)

**Schema Components**:
- `call_sessions`: Call metadata and tracking
- `interactions`: Conversation turns and intent classification
- `tool_executions`: Tool call logs with parameters and results
- `cache_data`: Temporary cache for API responses

#### 4.2 Audio Storage
- **Cloud Storage Buckets**
  - **Bucket 1**: Raw audio recordings (FLAC/WAV format)
  - **Bucket 2**: Transcriptions (JSON format)
  - Lifecycle policy: Archive to Coldline after 90 days
  - Retention policy: 7 years (compliance)
  
**Storage Structure**:
```
gs://birla-call-recordings/
  ├── YYYY/MM/DD/
  │   ├── call-{session-id}-raw.flac
  │   └── call-{session-id}-transcript.json
```

#### 4.3 Caching Layer
- **Cloud Memorystore (Redis)**
  - Cache frequent API responses (customer data, code validations)
  - Session state management
  - TTL: 5-15 minutes based on data type
  - Reduces load on external APIs

### 5. Monitoring & Logging

#### 5.1 Logging
- **Cloud Logging**
  - Application logs from LiveKit agents
  - API Gateway request/response logs
  - System logs from VMs
  - Error tracking and alerting
  - Log retention: 30 days (then archive to Cloud Storage)

#### 5.2 Monitoring
- **Cloud Monitoring**
  - VM instance metrics (CPU, memory, disk)
  - Call metrics (concurrent calls, duration, success rate)
  - API Gateway metrics (request rate, latency, errors)
  - Database metrics (connections, query performance)
  - Custom metrics: Intent recognition accuracy, tool success rate

#### 5.3 Alerting
- **Alert Policies**:
  - VM CPU > 85% for 5 minutes
  - API error rate > 5%
  - Database connection pool exhausted
  - Call failure rate > 10%
  - Storage quota > 80%

### 6. Security

#### 6.1 Network Security
- **VPC Network**
  - Private subnet for VMs and databases
  - Cloud NAT for outbound traffic
  - Firewall rules:
    - Allow incoming: Load balancer (443, 80)
    - Allow internal: VM-to-VM communication
    - Allow outbound: External APIs (whitelisted IPs)

#### 6.2 Authentication & Authorization
- **API Gateway**:
  - API key authentication for LiveKit agents
  - OAuth 2.0 for external APIs (Salesforce)
  - Secrets stored in Secret Manager

#### 6.3 Data Security
- **Encryption**:
  - At rest: All Cloud SQL and Cloud Storage data
  - In transit: TLS 1.3 for all API communications
  - Audio recordings: Customer PII encrypted

### 7. Call Transfer System

#### 7.1 Human Agent Transfer
- **Transfer Triggers**:
  - User explicitly requests human agent
  - AI agent unable to resolve query after 3 attempts
  - Detected sensitive/escalation scenarios

- **Transfer Process**:
  1. AI agent notifies user of transfer
  2. Call context (transcript, intent, customer data) sent to CRM
  3. Call transferred via IVR provider's queue system
  4. Human agent receives call with full context
  5. Call session updated with transfer status

- **IVR Provider Integration**:
  - SIP/WebRTC bridge for call handoff
  - Queue position management
  - Estimated wait time communication
  - Callback option if wait time > 5 minutes

### 8. Deployment & CI/CD

#### 8.1 Infrastructure as Code
- **Terraform**
  - Provision all GCP resources
  - Version controlled infrastructure
  - Separate environments (dev, staging, production)

#### 8.2 Deployment Pipeline
- **GitHub Actions / Cloud Build**
  - Automated testing for agent code
  - Build Docker images for agent workers
  - Deploy to Compute Engine instances
  - Rolling updates for zero downtime

#### 8.3 Container Strategy
- **Docker Containers**
  - LiveKit agent workers in containers
  - Orchestration: Docker Compose on each VM
  - Image registry: Artifact Registry

## Data Flow

### Typical Call Flow

1. **Call Initiation**
   - User dials support number
   - IVR provider receives call
   - Call routed to Load Balancer
   - Load Balancer assigns to available LiveKit VM

2. **Agent Interaction**
   - LiveKit agent worker picks up call
   - STT converts user speech to text
   - Intent classifier determines user query
   - Agent executes appropriate tools

3. **API Gateway Interaction**
   - Tool calls API Gateway endpoint
   - API Gateway aggregates multiple external API calls
   - Responses cached in Memorystore
   - Formatted response returned to agent

4. **Response Generation**
   - Agent processes tool results
   - Generates natural language response
   - TTS converts text to speech
   - Audio played to user

5. **Call Completion**
   - Interaction logged to Cloud SQL
   - Audio recording uploaded to Cloud Storage
   - Transcription saved as JSON
   - Metrics updated in monitoring

### Transfer to Human Agent Flow

1. Agent determines transfer needed
2. Agent explains transfer to user
3. API Gateway calls IVR provider API to initiate transfer
4. Call context pushed to CRM (Salesforce)
5. Call placed in human agent queue
6. LiveKit session ends, IVR takes over
7. Human agent receives call with full context

## Scalability Considerations

### Concurrent Call Capacity

- **Single VM**: 2-4 concurrent calls (conservative estimate)
- **Target Capacity**: 40 concurrent calls
- **Required VMs**: 10-20 instances (with headroom)
- **Auto-scaling**: Dynamically adjusts based on load

### Performance Optimizations

1. **API Response Caching**: Reduce external API latency
2. **Connection Pooling**: Reuse database connections
3. **Load Balancing**: Even distribution across VMs
4. **Geographic Distribution**: Deploy in region closest to users
5. **CDN for Static Assets**: If web interface added later

## Cost Optimization

1. **Auto-scaling Down**: Scale to minimum instances during off-peak
2. **Committed Use Discounts**: For baseline VM capacity
3. **Storage Lifecycle**: Archive old recordings to Coldline
4. **Spot VMs**: Use for non-critical dev/test environments
5. **API Caching**: Reduce external API call costs

## Disaster Recovery

1. **Automated Backups**: Daily Cloud SQL backups
2. **Multi-zone Deployment**: VMs across multiple zones
3. **Storage Redundancy**: Multi-regional Cloud Storage
4. **Health Checks**: Automatic VM replacement
5. **RTO**: 15 minutes (Recovery Time Objective)
6. **RPO**: 1 hour (Recovery Point Objective)

## Compliance & Audit

1. **Audio Retention**: 7-year retention for compliance
2. **Access Logs**: All data access logged and auditable
3. **PII Handling**: Customer data encrypted and access-controlled
4. **Audit Trail**: Complete interaction history
5. **GDPR Compliance**: Data deletion capabilities (if applicable)

## Future Enhancements

1. **Multi-lingual Support**: Additional language models
2. **Sentiment Analysis**: Real-time emotion detection
3. **Advanced Analytics**: Call pattern analysis, trend detection
4. **Web/Chat Interface**: Extend beyond voice to other channels
5. **ML Model Improvements**: Continuous training on interaction data
6. **Regional Deployment**: Multi-region for lower latency

## Technology Stack Summary

| Component | Technology |
|-----------|-----------|
| Compute | GCP Compute Engine (E2 instances) |
| Load Balancer | GCP HTTP(S) Load Balancer |
| Database | Cloud SQL (PostgreSQL) |
| Cache | Cloud Memorystore (Redis) |
| Storage | Cloud Storage (Multi-regional) |
| Monitoring | Cloud Monitoring & Cloud Logging |
| Container Registry | Artifact Registry |
| Secrets Management | Secret Manager |
| IaC | Terraform |
| CI/CD | GitHub Actions / Cloud Build |
| API Gateway | FastAPI on Compute Engine |
| Agent Runtime | Python 3.11+ with LiveKit SDK |
| Voice Processing | LiveKit STT/TTS |

## Deployment Phases

### Phase 1: MVP (Weeks 1-4)
- Single VM deployment
- Basic API Gateway
- Core tools implementation
- Cloud SQL setup
- Audio storage

### Phase 2: Production Ready (Weeks 5-8)
- Load balancing
- Auto-scaling configuration
- IVR integration
- Human agent transfer
- Monitoring & alerting

### Phase 3: Optimization (Weeks 9-12)
- Performance tuning
- Caching implementation
- Advanced monitoring
- Cost optimization
- Documentation & training

---

**Document Version**: 1.0  
**Last Updated**: October 16, 2025  
**Author**: Architecture Team

