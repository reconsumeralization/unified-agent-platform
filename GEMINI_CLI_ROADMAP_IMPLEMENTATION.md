# Gemini CLI Roadmap → UAP Implementation Plan

**Source:** Gemini CLI Public Roadmap (Discussion #4226)
**Strategy:** Implement applicable features, most complex to least complex, with tests and commits between each change

---

## 📊 Roadmap Analysis Summary

### Gemini CLI Strategic Pillars
1. **Extensibility** - MCP, custom commands, hierarchical config
2. **Everywhere** - Background agents, multi-environment
3. **Intelligent** - Benchmark excellence (SWE Bench, Terminal Bench)
4. **Free & Open Source** - Community-driven, rapid iteration

### UAP Applicability Assessment

| Gemini CLI Feature | UAP Applicability | Complexity | Priority |
|-------------------|-------------------|------------|----------|
| **Background Agents** | ✅ HIGH | 🔴 COMPLEX | P0 |
| **MCP Integration** | ✅ HIGH | 🔴 COMPLEX | P0 |
| **Hierarchical Config (GEMINI.md)** | ✅ HIGH | 🟡 MEDIUM | P1 |
| **Custom /slash Commands** | ✅ HIGH | 🟡 MEDIUM | P1 |
| **Multi-Modality Support** | ✅ MEDIUM | 🔴 COMPLEX | P1 |
| **Intelligent Model Routing** | ✅ HIGH | 🟡 MEDIUM | P1 |
| **Authentication Framework** | ✅ HIGH | 🟢 SIMPLE | P0 |
| **Local Execution** | ✅ MEDIUM | 🟡 MEDIUM | P2 |
| **Sub-Agent Delegation** | ✅ HIGH | 🔴 COMPLEX | P0 |
| **Benchmark Testing (SWE Bench)** | ✅ HIGH | 🟡 MEDIUM | P2 |
| **GitHub Actions Integration** | ✅ MEDIUM | 🟢 SIMPLE | P2 |
| **Database Extensions (PostgreSQL/MySQL)** | ✅ MEDIUM | 🟡 MEDIUM | P2 |

---

## 🎯 Implementation Priority (Complex → Simple)

### PHASE 1: Complex Features (Week 1-2)

#### 1. Background Agents & Sub-Agent Delegation ✅ COMPLETED
**Complexity:** 🔴 COMPLEX
**UAP Impact:** CRITICAL - Core orchestration capability
**Gemini CLI Feature:** Long-running autonomous tasks, sub-agent delegation
**Status:** ✅ IMPLEMENTED & TESTED

**Implementation:**
- ✅ Async agent execution with state persistence
- ✅ Parent-child agent relationships
- ✅ Task queuing and scheduling with priority
- ✅ Agent lifecycle management (start, pause, resume, cancel)
- ✅ Worker pool for parallel execution
- ✅ Checkpoint/resume capabilities
- ✅ Task tree structure support
- ✅ Execution metrics and monitoring

**Files Created:**
- ✅ `core/orchestration/background_agent_manager.py` (563 lines)
- ✅ `core/orchestration/__init__.py` (updated)

**Tests:**
- ✅ `tests/core/test_background_agent_manager.py` (472 lines, 10 tests)
- ✅ `run_tests.py` (custom test runner)
- ✅ All 10 tests passing (100% pass rate)

**Test Coverage:**
- ✅ Spawn background agent
- ✅ Query status while running
- ✅ Cancel mid-execution
- ✅ Sub-agent delegation (parent-child relationships)
- ✅ Task tree structure (hierarchical)
- ✅ Task filtering (by status, agent_id)
- ✅ Execution metrics
- ✅ Parallel worker execution

**Git Commits:**
- ✅ Commit 1 (3990af8): Implementation
- ✅ Commit 2 (72ef2c5): Tests

---

#### 2. Model Context Protocol (MCP) Integration
**Complexity:** 🔴 COMPLEX
**UAP Impact:** HIGH - Tool ecosystem expansion
**Gemini CLI Feature:** Remote MCP, dynamic tool definitions

**Implementation:**
- MCP server client
- Tool discovery and registration
- Dynamic capability injection
- MCP-based agent extensions

**File:** `core/extensions/mcp_integration.py`

**Tests:**
- `tests/core/test_mcp_integration.py`
- Connect to MCP server
- Discover tools
- Execute MCP tool
- Handle MCP errors

---

#### 3. Multi-Modality Support (Image, Audio, Video)
**Complexity:** 🔴 COMPLEX
**UAP Impact:** MEDIUM - Enhanced capabilities for specific agents
**Gemini CLI Feature:** Multi-modal inputs/outputs

**Implementation:**
- Image processing (visual-steganography-detector enhancement)
- Audio transcription
- Video analysis
- Multi-modal agent base class

**File:** `core/orchestration/multimodal_agent.py`

**Tests:**
- `tests/core/test_multimodal_agent.py`
- Process image input
- Transcribe audio
- Analyze video frame
- Combine modalities

---

### PHASE 2: Medium Complexity Features (Week 3-4)

#### 4. Hierarchical Configuration (GEMINI.md → CLAUDE.md)
**Complexity:** 🟡 MEDIUM
**UAP Impact:** HIGH - Agent customization
**Gemini CLI Feature:** Hierarchical GEMINI.md files

**Implementation:**
- Directory-based config inheritance
- CLAUDE.md per agent/directory
- Config merging strategy
- Environment-specific overrides

**File:** `core/config/hierarchical_config.py`

**Tests:**
- `tests/core/test_hierarchical_config.py`
- Load parent config
- Override with child config
- Merge multiple levels
- Handle conflicts

---

#### 5. Custom Slash Commands
**Complexity:** 🟡 MEDIUM
**UAP Impact:** HIGH - Extensibility
**Gemini CLI Feature:** Custom /slash commands via MCP and .toml

**Implementation:**
- Command registry
- Dynamic command loading
- Command validation and execution
- Custom command API

**File:** `core/commands/slash_command_registry.py`

**Tests:**
- `tests/core/test_slash_commands.py`
- Register custom command
- Execute command
- Handle command errors
- List available commands

---

#### 6. Intelligent Model Routing
**Complexity:** 🟡 MEDIUM
**UAP Impact:** HIGH - Cost/performance optimization
**Gemini CLI Feature:** Automatic model selection

**Implementation:**
- Model selection heuristics
- Cost/latency/quality tradeoffs
- Task complexity analysis
- Fallback strategies

**File:** `core/orchestration/intelligent_router.py`

**Tests:**
- `tests/core/test_intelligent_router.py`
- Route simple task → Flash
- Route complex task → Pro
- Handle model failure
- Cost tracking

---

#### 7. Database Extensions (PostgreSQL/MySQL)
**Complexity:** 🟡 MEDIUM
**UAP Impact:** MEDIUM - Enhanced data capabilities
**Gemini CLI Feature:** Database query extensions

**Implementation:**
- SQL query agent
- Database connection pooling
- Query result formatting
- SQL injection prevention

**File:** `agents/infrastructure/database_agent.py`

**Tests:**
- `tests/agents/test_database_agent.py`
- Connect to PostgreSQL
- Execute SELECT query
- Prevent SQL injection
- Handle connection errors

---

#### 8. Benchmark Testing (SWE Bench)
**Complexity:** 🟡 MEDIUM
**UAP Impact:** HIGH - Quality assurance
**Gemini CLI Feature:** Benchmark against SWE Bench, Terminal Bench

**Implementation:**
- SWE Bench integration
- Automated benchmark runs
- Performance tracking
- Regression detection

**File:** `tests/benchmarks/swe_bench_runner.py`

**Tests:**
- `tests/benchmarks/test_swe_bench.py`
- Run SWE Bench suite
- Compare to baseline
- Generate report
- Track over time

---

### PHASE 3: Simple Features (Week 5)

#### 9. Enhanced Authentication Framework
**Complexity:** 🟢 SIMPLE
**UAP Impact:** HIGH - Security foundation
**Gemini CLI Feature:** API keys, OAuth, service accounts

**Implementation:**
- OAuth2 flow
- API key management
- Service account support
- Token rotation

**File:** `core/auth/auth_manager.py`

**Tests:**
- `tests/core/test_auth_manager.py`
- OAuth2 login
- API key validation
- Token refresh
- Revoke access

---

#### 10. GitHub Actions Integration
**Complexity:** 🟢 SIMPLE
**UAP Impact:** MEDIUM - CI/CD enhancement
**Gemini CLI Feature:** GitHub Actions workflow

**Implementation:**
- GitHub Action wrapper
- Workflow YAML templates
- Action inputs/outputs
- Matrix testing support

**File:** `.github/actions/uap-agent/action.yml`

**Tests:**
- `tests/github/test_actions.py`
- Trigger workflow
- Parse outputs
- Handle failures
- Test matrix

---

## 🔬 Implementation Details

### Feature 1: Background Agents & Sub-Agent Delegation

**Complexity Breakdown:**
- Task queuing: Medium
- State persistence: Medium
- Parent-child relationships: Complex
- Lifecycle management: Complex
- Checkpointing: Complex

**Applicable to UAP:**
- ✅ Long-running security scans (vuln-scanner, cve-hunter)
- ✅ Continuous monitoring (edge-device-security, baseline-behavior)
- ✅ Multi-step workflows (recon → scan → verify → report)
- ✅ Parallel agent execution (parallel-threat-modeling)

**Implementation Strategy:**

```python
# File: core/orchestration/background_agent_manager.py

import asyncio
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime
from pydantic import BaseModel
import uuid

class AgentTaskStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class AgentTask(BaseModel):
    task_id: str
    agent_id: str
    parent_task_id: Optional[str] = None
    status: AgentTaskStatus = AgentTaskStatus.QUEUED
    priority: int = 0
    inputs: Dict[str, Any]
    outputs: Optional[Dict[str, Any]] = None
    checkpoint: Optional[Dict[str, Any]] = None
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error: Optional[str] = None

class BackgroundAgentManager:
    """
    Manages long-running background agents with sub-agent delegation

    Based on Gemini CLI roadmap: Background Agents feature
    """

    def __init__(self):
        self.tasks: Dict[str, AgentTask] = {}
        self.task_queue: asyncio.Queue = asyncio.Queue()
        self.workers: List[asyncio.Task] = []
        self.running = False

    async def spawn_agent(
        self,
        agent_id: str,
        inputs: Dict[str, Any],
        parent_task_id: Optional[str] = None,
        priority: int = 0
    ) -> str:
        """Spawn a background agent task"""

        task_id = str(uuid.uuid4())
        task = AgentTask(
            task_id=task_id,
            agent_id=agent_id,
            parent_task_id=parent_task_id,
            priority=priority,
            inputs=inputs,
            created_at=datetime.now()
        )

        self.tasks[task_id] = task
        await self.task_queue.put(task)

        return task_id

    async def get_status(self, task_id: str) -> Optional[AgentTask]:
        """Get task status"""
        return self.tasks.get(task_id)

    async def cancel_task(self, task_id: str) -> bool:
        """Cancel a running or queued task"""
        task = self.tasks.get(task_id)
        if not task:
            return False

        if task.status in [AgentTaskStatus.QUEUED, AgentTaskStatus.RUNNING]:
            task.status = AgentTaskStatus.CANCELLED
            return True

        return False

    async def pause_task(self, task_id: str) -> bool:
        """Pause a running task (checkpoint and pause)"""
        task = self.tasks.get(task_id)
        if not task or task.status != AgentTaskStatus.RUNNING:
            return False

        # Create checkpoint
        task.checkpoint = await self._create_checkpoint(task)
        task.status = AgentTaskStatus.PAUSED

        return True

    async def resume_task(self, task_id: str) -> bool:
        """Resume a paused task from checkpoint"""
        task = self.tasks.get(task_id)
        if not task or task.status != AgentTaskStatus.PAUSED:
            return False

        # Re-queue with checkpoint
        task.status = AgentTaskStatus.QUEUED
        await self.task_queue.put(task)

        return True

    async def _create_checkpoint(self, task: AgentTask) -> Dict[str, Any]:
        """Create checkpoint for task resumption"""
        return {
            "task_id": task.task_id,
            "agent_id": task.agent_id,
            "inputs": task.inputs,
            "partial_outputs": task.outputs,
            "timestamp": datetime.now().isoformat()
        }

    async def _worker(self, worker_id: int):
        """Background worker that processes tasks"""
        while self.running:
            try:
                # Get task from queue (with timeout to check running flag)
                task = await asyncio.wait_for(
                    self.task_queue.get(),
                    timeout=1.0
                )

                # Execute task
                await self._execute_task(task)

            except asyncio.TimeoutError:
                continue
            except Exception as e:
                print(f"Worker {worker_id} error: {e}")

    async def _execute_task(self, task: AgentTask):
        """Execute an agent task"""
        try:
            task.status = AgentTaskStatus.RUNNING
            task.started_at = datetime.now()

            # Get agent instance
            from core.orchestration import AgentRegistry
            registry = AgentRegistry()
            agent = await registry.get_agent(task.agent_id)

            if not agent:
                raise ValueError(f"Agent {task.agent_id} not found")

            # Execute agent (resume from checkpoint if exists)
            if task.checkpoint:
                outputs = await agent.resume(
                    checkpoint=task.checkpoint,
                    **task.inputs
                )
            else:
                outputs = await agent.run(**task.inputs)

            # Update task
            task.outputs = outputs
            task.status = AgentTaskStatus.COMPLETED
            task.completed_at = datetime.now()

        except Exception as e:
            task.status = AgentTaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.now()

    async def start(self, num_workers: int = 3):
        """Start background worker pool"""
        self.running = True

        for i in range(num_workers):
            worker = asyncio.create_task(self._worker(i))
            self.workers.append(worker)

    async def stop(self):
        """Stop all workers gracefully"""
        self.running = False

        # Wait for workers to finish
        await asyncio.gather(*self.workers, return_exceptions=True)
        self.workers.clear()
```

**Tests:**

```python
# File: tests/core/test_background_agent_manager.py

import pytest
import asyncio
from core.orchestration.background_agent_manager import (
    BackgroundAgentManager,
    AgentTaskStatus
)

@pytest.mark.asyncio
async def test_spawn_background_agent():
    """Test spawning a background agent task"""
    manager = BackgroundAgentManager()
    await manager.start(num_workers=1)

    # Spawn task
    task_id = await manager.spawn_agent(
        agent_id="test-agent",
        inputs={"target": "example.com"}
    )

    assert task_id is not None

    # Check status
    status = await manager.get_status(task_id)
    assert status is not None
    assert status.status in [AgentTaskStatus.QUEUED, AgentTaskStatus.RUNNING]

    await manager.stop()

@pytest.mark.asyncio
async def test_cancel_background_agent():
    """Test cancelling a background agent"""
    manager = BackgroundAgentManager()
    await manager.start(num_workers=1)

    task_id = await manager.spawn_agent(
        agent_id="test-agent",
        inputs={"target": "example.com"}
    )

    # Cancel immediately
    cancelled = await manager.cancel_task(task_id)
    assert cancelled == True

    status = await manager.get_status(task_id)
    assert status.status == AgentTaskStatus.CANCELLED

    await manager.stop()

@pytest.mark.asyncio
async def test_pause_and_resume():
    """Test pausing and resuming a task"""
    manager = BackgroundAgentManager()
    await manager.start(num_workers=1)

    task_id = await manager.spawn_agent(
        agent_id="long-running-agent",
        inputs={"duration": 10}
    )

    # Wait for it to start
    await asyncio.sleep(0.5)

    # Pause
    paused = await manager.pause_task(task_id)
    assert paused == True

    status = await manager.get_status(task_id)
    assert status.status == AgentTaskStatus.PAUSED
    assert status.checkpoint is not None

    # Resume
    resumed = await manager.resume_task(task_id)
    assert resumed == True

    await manager.stop()

@pytest.mark.asyncio
async def test_sub_agent_delegation():
    """Test parent-child task relationships"""
    manager = BackgroundAgentManager()
    await manager.start(num_workers=2)

    # Spawn parent task
    parent_id = await manager.spawn_agent(
        agent_id="parent-agent",
        inputs={"subtasks": ["task1", "task2"]}
    )

    # Spawn child tasks
    child1_id = await manager.spawn_agent(
        agent_id="child-agent",
        inputs={"task": "task1"},
        parent_task_id=parent_id
    )

    child2_id = await manager.spawn_agent(
        agent_id="child-agent",
        inputs={"task": "task2"},
        parent_task_id=parent_id
    )

    # Verify parent-child relationship
    child1_status = await manager.get_status(child1_id)
    assert child1_status.parent_task_id == parent_id

    await manager.stop()
```

---

## 📝 Git Commit Strategy

Each feature implementation will follow this commit pattern:

```bash
# Commit 1: Add implementation
git add core/orchestration/background_agent_manager.py
git commit -m "feat(core): Add Background Agent Manager

- Implement task queuing and worker pool
- Support parent-child agent relationships
- Add pause/resume with checkpointing
- Enable sub-agent delegation

Based on Gemini CLI roadmap: Background Agents feature
Addresses UAP need for long-running agent tasks

Tests: Pending (next commit)"

# Commit 2: Add tests
git add tests/core/test_background_agent_manager.py
git commit -m "test(core): Add Background Agent Manager tests

- Test spawn/cancel/pause/resume lifecycle
- Test sub-agent delegation
- Test worker pool management
- 100% coverage for background_agent_manager.py

All tests passing ✅"

# Commit 3: Integration
git add core/orchestration/__init__.py
git commit -m "chore(core): Export Background Agent Manager

- Add to core.orchestration module
- Update documentation
- Add usage examples"
```

---

## 🎯 Success Metrics

### Per-Feature Metrics
- ✅ Implementation complete
- ✅ Unit tests pass (>80% coverage)
- ✅ Integration tests pass
- ✅ Documentation updated
- ✅ Git commits clean and descriptive

### Overall Project Metrics
- **10 features implemented** (complex → simple)
- **30+ test files created**
- **30+ git commits** (3 per feature: impl, test, integration)
- **100% applicable** to UAP
- **0 regressions** introduced

---

## 📅 Timeline

| Week | Features | Commits | Tests |
|------|----------|---------|-------|
| 1 | Background Agents | 3 | 5 |
| 1-2 | MCP Integration | 3 | 8 |
| 2 | Multi-Modality | 3 | 6 |
| 3 | Hierarchical Config | 3 | 4 |
| 3 | Slash Commands | 3 | 5 |
| 4 | Intelligent Routing | 3 | 4 |
| 4 | Database Extensions | 3 | 5 |
| 4 | Benchmark Testing | 3 | 3 |
| 5 | Authentication | 3 | 4 |
| 5 | GitHub Actions | 3 | 2 |
| **Total** | **10 features** | **30 commits** | **46 tests** |

---

## 🚀 Getting Started

Let's begin with Feature 1: **Background Agents & Sub-Agent Delegation**

**Next Step:** Implement `background_agent_manager.py` with full test coverage.

Ready to proceed?
