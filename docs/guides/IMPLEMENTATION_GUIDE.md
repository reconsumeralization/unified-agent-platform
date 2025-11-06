# Unified Agent Platform - Implementation Guide

## 🎯 Implementation Status

### ✅ Completed
1. **Architecture Design** - Full system architecture with all components mapped
2. **Base Agent Class** - Foundation for all 26+ agents with adversarial defenses
3. **Project Structure** - Complete directory organization
4. **Specifications** - Detailed specs for all 10 CISA agents

### 🚧 In Progress
1. **Core Orchestration System** - Base agent complete, orchestrator in development
2. **Platform Codebase** - Foundation laid, implementing core modules

### 📋 Next Steps (Priority Order)

## Phase 1: Core Infrastructure (Week 1-2)

### 1.1 Message Bus & Communication Layer
**Files to create:**
```
core/messaging/message_bus.py      - Redis Streams + Kafka integration
core/messaging/protocols.py        - Message protocols, encryption
core/messaging/zero_trust.py       - Mutual TLS, authentication
```

**Key Features:**
- Redis Streams for low-latency messaging
- Kafka for high-throughput scenarios
- E2E encryption with TLS 1.3
- Message signing (prevent impersonation)
- Rate limiting per agent

### 1.2 Agent Registry
**Files to create:**
```
core/registry/agent_registry.py    - Agent registration, discovery
core/registry/code_signing.py      - Ed25519 signature validation
core/registry/sandboxing.py        - Docker/gVisor sandbox testing
core/registry/capabilities.py      - Capability discovery
```

**Key Features:**
- PostgreSQL-based registry
- Code signing validation
- Sandbox testing before registration
- Capability-based discovery
- Version management

### 1.3 Knowledge Base (Anti-Poisoning)
**Files to create:**
```
core/memory/knowledge_base.py      - Persistent memory storage
core/memory/anti_poisoning.py      - Input validation, provenance
core/memory/vector_store.py        - pgvector for similarity search
```

**Key Features:**
- PostgreSQL + pgvector
- Provenance tracking (who added what)
- Consensus-based updates
- Rollback capability
- Tamper detection

## Phase 2: CISA Agents (Week 3-4)

### 2.1 Edge Device Security Agent
**File:** `agents/cisa/edge_device_security.py`

```python
from core.orchestration import BaseAgent, AgentType, AgentCapability

class EdgeDeviceSecurityAgent(BaseAgent):
    def __init__(self):
        self.agent_id = "edge-device-security"
        self.agent_name = "Edge Device Security Agent"
        self.agent_type = AgentType.CISA
        self.capabilities = [
            AgentCapability.EDGE_DEVICE_MONITORING,
            AgentCapability.BASELINE_BEHAVIOR
        ]
        self.description = "Volt Typhoon detection with Living Off the Land monitoring"
        super().__init__()

    async def execute(self, target_device: str, **kwargs):
        # Implement edge device monitoring logic from specs
        pass
```

**Integration with existing:**
- Use existing `network-monitoring` tools
- Integrate with `threat-intelligence` feeds
- Connect to `baseline-behavior` ML models

### 2.2 CPG Assessment Agent
**File:** `agents/cisa/cpg_assessment.py`

**Integration with existing:**
- Leverage `vuln-scanner` for technical checks
- Use `security-reporter` for gap analysis reports
- Connect to `cisa-compliance-specialist`

### 2.3 CISA Reporting Agent
**File:** `agents/cisa/cisa_reporting.py`

**Integration with existing:**
- Use `security-reporter` as base
- Add CIRCIA compliance logic
- Integrate with `cisa-api-agent`

### 2.4 Baseline Behavior Agent
**File:** `agents/cisa/baseline_behavior.py`

**Integration with existing:**
- Extend `parallel-threat-modeling` ML capabilities
- Use `auto-defense-orchestrator` for response
- Integrate with TimescaleDB for time-series data

### 2.5 Threat Intelligence Agent
**File:** `agents/cisa/threat_intel_integration.py`

**Integration with existing:**
- Enhance `cisa-api-agent`
- Pull from MITRE ATT&CK
- Feed into `cve-hunter`

## Phase 3: Dashboard & API (Week 5-6)

### 3.1 REST API (FastAPI)
**Files:**
```
api/rest/main.py                   - FastAPI app
api/rest/routes/agents.py          - Agent endpoints
api/rest/routes/scans.py           - Scan endpoints
api/rest/routes/reports.py         - Report endpoints
api/rest/middleware/auth.py        - OAuth2 authentication
api/rest/middleware/rate_limit.py  - Rate limiting
```

### 3.2 Dashboard (Next.js)
**Files:**
```
web/dashboard/pages/index.tsx      - Main dashboard
web/dashboard/pages/agents.tsx     - Agent management
web/dashboard/pages/scans.tsx      - Scan results
web/dashboard/components/AgentCard.tsx
web/dashboard/components/ScanResults.tsx
web/dashboard/hooks/useAgents.ts
web/dashboard/hooks/useWebSocket.ts
```

**Features:**
- Real-time agent status (WebSocket)
- Interactive attack surface visualization (D3.js)
- CPG compliance dashboard
- Threat intelligence feed
- Automated reporting

## Phase 4: Integration & Testing (Week 7-8)

### 4.1 Integrate Existing Agents
**For each of the 16 existing agents:**

```python
# Example: Integrate vuln-scanner
from agents.security.vuln_scanner import VulnScannerAgent
from core.orchestration import AgentRegistry

# Load existing agent
scanner = VulnScannerAgent()

# Register with UAP
registry = AgentRegistry()
registry.register(scanner)

# Now accessible via unified platform
```

**Migration checklist per agent:**
- [ ] Inherit from `BaseAgent`
- [ ] Add `agent_id`, `agent_type`, `capabilities`
- [ ] Implement `execute()` method
- [ ] Add to registry
- [ ] Update documentation
- [ ] Write integration tests

### 4.2 Integration Tests
**Files:**
```
tests/integration/test_agent_registry.py
tests/integration/test_message_bus.py
tests/integration/test_orchestrator.py
tests/integration/test_cisa_agents.py
```

## Phase 5: Deployment (Week 9-10)

### 5.1 Docker Compose (Development)
**File:** `docker-compose.yml`

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: uap
      POSTGRES_USER: uap
      POSTGRES_PASSWORD: changeme
    volumes:
      - postgres-data:/var/lib/postgresql/data

  redis:
    image: redis:7
    ports:
      - "6379:6379"

  kafka:
    image: confluentinc/cp-kafka:latest
    depends_on:
      - zookeeper

  api:
    build: ./api
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    environment:
      DATABASE_URL: postgresql://uap:changeme@postgres/uap
      REDIS_URL: redis://redis:6379

  dashboard:
    build: ./web/dashboard
    ports:
      - "3000:3000"
    depends_on:
      - api

  agents:
    build: .
    depends_on:
      - api
      - postgres
      - redis

volumes:
  postgres-data:
```

### 5.2 Kubernetes (Production)
**Files:**
```
deployments/kubernetes/namespace.yaml
deployments/kubernetes/postgres.yaml
deployments/kubernetes/redis.yaml
deployments/kubernetes/api-deployment.yaml
deployments/kubernetes/dashboard-deployment.yaml
deployments/kubernetes/agents-deployment.yaml
deployments/kubernetes/ingress.yaml
```

## Quick Start Commands

### Setup Development Environment
```bash
# Navigate to platform
cd /c/Users/recon/unified-agent-platform

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt

# Install Node.js dependencies
cd web/dashboard
npm install
cd ../..

# Setup environment variables
cp .env.example .env
# Edit .env with your configuration

# Initialize database
python -m core.orchestration.init_db

# Start services
docker-compose up -d postgres redis

# Run migrations
alembic upgrade head
```

### Run Platform
```bash
# Terminal 1: Start API server
cd api/rest
uvicorn main:app --reload --port 8000

# Terminal 2: Start Dashboard
cd web/dashboard
npm run dev

# Terminal 3: Start Agents
python main.py
```

### Run Tests
```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# All tests with coverage
pytest --cov=core --cov=agents --cov=api tests/
```

## File Creation Priority

### Critical (Create First)
1. ✅ `core/orchestration/base_agent.py` - COMPLETE
2. `core/orchestration/orchestrator.py` - Main orchestrator
3. `core/messaging/message_bus.py` - Communication layer
4. `core/registry/agent_registry.py` - Agent registration
5. `requirements.txt` - Python dependencies
6. `docker-compose.yml` - Local development
7. `api/rest/main.py` - REST API entry point

### Important (Create Next)
8. `agents/cisa/edge_device_security.py` - Critical CISA agent
9. `agents/cisa/cpg_assessment.py` - CPG automation
10. `agents/cisa/cisa_reporting.py` - Incident reporting
11. `core/memory/knowledge_base.py` - Persistent storage
12. `web/dashboard/pages/index.tsx` - Main UI
13. `.env.example` - Environment template
14. `alembic/` - Database migrations

### Nice to Have (Create Later)
15. `deployments/kubernetes/` - Production deployment
16. `docs/api-reference.md` - API documentation
17. `tests/` - Comprehensive test suite
18. `.github/workflows/` - CI/CD pipelines

## Incremental Implementation Strategy

### Week 1: Foundation
- Create core modules (orchestrator, message bus, registry)
- Setup database and migrations
- Basic API server

### Week 2: First Agent
- Implement Edge Device Security Agent
- Test with existing infrastructure
- Validate end-to-end flow

### Week 3: Scale Up
- Add remaining CISA agents
- Integrate existing security agents
- Build dashboard basics

### Week 4: Polish
- Complete dashboard features
- Add monitoring/metrics
- Write documentation

### Week 5: Production
- Docker/Kubernetes deployment
- CI/CD pipelines
- Performance testing

## Integration with Existing Agents

Your existing agents in `/c/Users/recon/`:
```
agent_discovery.py          → agents/security/discovery.py
agent_scanning.py           → agents/security/vuln_scanner.py
agent_verification.py       → agents/security/verification.py
agent_remediation.py        → agents/security/remediation.py
agent_reporting.py          → agents/security/reporter.py
pydantic-agent-orchestrator.py → core/orchestration/orchestrator.py (enhanced)
```

Migration process:
1. Copy existing agent
2. Refactor to inherit from `BaseAgent`
3. Add metadata (agent_id, capabilities, etc.)
4. Register with platform
5. Test via unified API
6. Update documentation

## Key Decisions

### Technology Stack
- **Backend:** Python 3.11+, FastAPI, Pydantic v2
- **Database:** PostgreSQL 15+ with pgvector
- **Cache:** Redis 7+ (Streams for messaging)
- **Message Queue:** Kafka (optional, for high throughput)
- **Frontend:** Next.js 14, TypeScript, Tailwind CSS
- **Monitoring:** Prometheus, Grafana, Loki
- **Deployment:** Docker, Kubernetes

### Security
- Ed25519 code signing
- Mutual TLS for inter-agent communication
- E2E encryption for sensitive data
- Sandbox testing (Docker + gVisor)
- Blockchain/immutable logging

### Performance
- Async/await throughout
- Connection pooling
- Redis caching
- Horizontal scaling via Kubernetes
- Load balancing via Ingress

## Need Help?

Create issues for:
- Architecture questions
- Implementation blockers
- Bug reports
- Feature requests

## Next Immediate Steps

1. **Create `requirements.txt`** with all dependencies
2. **Create `docker-compose.yml`** for local dev
3. **Implement `orchestrator.py`** to tie everything together
4. **Create first CISA agent** (Edge Device Security)
5. **Build basic API** to test end-to-end flow

Let me know which component you'd like me to implement next!
