#!/usr/bin/env python3
"""
Background Agent Manager

Manages long-running background agents with sub-agent delegation, task queuing,
and checkpoint/resume capabilities.

Based on Gemini CLI roadmap: Background Agents feature
Enables UAP agents to run autonomously in the background with full lifecycle management.
"""

import asyncio
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
from datetime import datetime
from pydantic import BaseModel, Field
import uuid
import json
from pathlib import Path

# ============================================================
# ENUMS & MODELS
# ============================================================

class AgentTaskStatus(str, Enum):
    """Agent task execution status"""
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskPriority(int, Enum):
    """Task priority levels (higher number = higher priority)"""
    LOW = 0
    NORMAL = 5
    HIGH = 10
    CRITICAL = 20

class AgentTask(BaseModel):
    """Background agent task model"""
    task_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str = Field(..., description="Agent to execute")
    parent_task_id: Optional[str] = Field(None, description="Parent task for sub-agents")
    status: AgentTaskStatus = Field(default=AgentTaskStatus.QUEUED)
    priority: int = Field(default=TaskPriority.NORMAL, description="Task priority")

    # Execution context
    inputs: Dict[str, Any] = Field(default_factory=dict)
    outputs: Optional[Dict[str, Any]] = Field(None)
    checkpoint: Optional[Dict[str, Any]] = Field(None)

    # Timestamps
    created_at: datetime = Field(default_factory=datetime.now)
    started_at: Optional[datetime] = Field(None)
    completed_at: Optional[datetime] = Field(None)
    paused_at: Optional[datetime] = Field(None)

    # Error tracking
    error: Optional[str] = Field(None)
    retry_count: int = Field(default=0)
    max_retries: int = Field(default=3)

    # Metadata
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @property
    def duration(self) -> Optional[float]:
        """Calculate task duration in seconds"""
        if self.started_at and self.completed_at:
            return (self.completed_at - self.started_at).total_seconds()
        return None

    @property
    def is_terminal(self) -> bool:
        """Check if task is in terminal state"""
        return self.status in [
            AgentTaskStatus.COMPLETED,
            AgentTaskStatus.FAILED,
            AgentTaskStatus.CANCELLED
        ]

class TaskMetrics(BaseModel):
    """Task execution metrics"""
    total_tasks: int = 0
    queued_tasks: int = 0
    running_tasks: int = 0
    completed_tasks: int = 0
    failed_tasks: int = 0
    cancelled_tasks: int = 0
    avg_duration_seconds: float = 0.0

# ============================================================
# BACKGROUND AGENT MANAGER
# ============================================================

class BackgroundAgentManager:
    """
    Manages long-running background agents with sub-agent delegation

    Features:
    - Asynchronous task queuing with priority
    - Worker pool for parallel execution
    - Pause/resume with checkpointing
    - Parent-child agent relationships
    - Automatic retries on failure
    - Persistent task storage
    """

    def __init__(
        self,
        num_workers: int = 3,
        task_storage_path: Optional[str] = None
    ):
        """
        Initialize Background Agent Manager

        Args:
            num_workers: Number of parallel worker threads
            task_storage_path: Path to persist tasks (optional)
        """
        self.num_workers = num_workers
        self.task_storage_path = Path(task_storage_path) if task_storage_path else None

        # Task storage
        self.tasks: Dict[str, AgentTask] = {}
        self.task_queue: asyncio.PriorityQueue = asyncio.PriorityQueue()

        # Worker management
        self.workers: List[asyncio.Task] = []
        self.running = False

        # Callbacks
        self.on_task_complete: List[Callable] = []
        self.on_task_error: List[Callable] = []

        # Load persisted tasks if storage path provided
        if self.task_storage_path:
            self._load_tasks()

    # ============================================================
    # TASK MANAGEMENT
    # ============================================================

    async def spawn_agent(
        self,
        agent_id: str,
        inputs: Dict[str, Any],
        parent_task_id: Optional[str] = None,
        priority: int = TaskPriority.NORMAL,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Spawn a background agent task

        Args:
            agent_id: ID of agent to execute
            inputs: Agent execution inputs
            parent_task_id: Parent task ID for sub-agents
            priority: Task priority (higher = sooner)
            metadata: Additional task metadata

        Returns:
            task_id: Unique task identifier
        """
        task = AgentTask(
            agent_id=agent_id,
            parent_task_id=parent_task_id,
            priority=priority,
            inputs=inputs,
            metadata=metadata or {}
        )

        # Store task
        self.tasks[task.task_id] = task

        # Add to queue (negative priority for max-heap behavior)
        await self.task_queue.put((-priority, task.created_at, task.task_id))

        # Persist if storage enabled
        if self.task_storage_path:
            self._persist_task(task)

        return task.task_id

    async def get_status(self, task_id: str) -> Optional[AgentTask]:
        """Get task status"""
        return self.tasks.get(task_id)

    async def get_task_tree(self, root_task_id: str) -> Dict[str, List[str]]:
        """
        Get task tree (parent and all children)

        Returns:
            tree: {task_id: [child_task_ids]}
        """
        tree = {}

        def build_tree(task_id: str):
            children = [
                t.task_id for t in self.tasks.values()
                if t.parent_task_id == task_id
            ]
            tree[task_id] = children

            for child_id in children:
                build_tree(child_id)

        build_tree(root_task_id)
        return tree

    async def list_tasks(
        self,
        status: Optional[AgentTaskStatus] = None,
        agent_id: Optional[str] = None
    ) -> List[AgentTask]:
        """
        List tasks with optional filtering

        Args:
            status: Filter by status
            agent_id: Filter by agent ID

        Returns:
            tasks: List of matching tasks
        """
        tasks = list(self.tasks.values())

        if status:
            tasks = [t for t in tasks if t.status == status]

        if agent_id:
            tasks = [t for t in tasks if t.agent_id == agent_id]

        return tasks

    # ============================================================
    # LIFECYCLE OPERATIONS
    # ============================================================

    async def cancel_task(self, task_id: str, reason: Optional[str] = None) -> bool:
        """
        Cancel a running or queued task

        Args:
            task_id: Task to cancel
            reason: Cancellation reason

        Returns:
            success: True if cancelled, False if already terminal
        """
        task = self.tasks.get(task_id)
        if not task or task.is_terminal:
            return False

        task.status = AgentTaskStatus.CANCELLED
        task.completed_at = datetime.now()

        if reason:
            task.metadata["cancellation_reason"] = reason

        # Persist
        if self.task_storage_path:
            self._persist_task(task)

        return True

    async def pause_task(self, task_id: str) -> bool:
        """
        Pause a running task (create checkpoint)

        Args:
            task_id: Task to pause

        Returns:
            success: True if paused, False if not running
        """
        task = self.tasks.get(task_id)
        if not task or task.status != AgentTaskStatus.RUNNING:
            return False

        # Create checkpoint
        task.checkpoint = await self._create_checkpoint(task)
        task.status = AgentTaskStatus.PAUSED
        task.paused_at = datetime.now()

        # Persist
        if self.task_storage_path:
            self._persist_task(task)

        return True

    async def resume_task(self, task_id: str) -> bool:
        """
        Resume a paused task from checkpoint

        Args:
            task_id: Task to resume

        Returns:
            success: True if resumed, False if not paused
        """
        task = self.tasks.get(task_id)
        if not task or task.status != AgentTaskStatus.PAUSED:
            return False

        # Re-queue with same priority
        task.status = AgentTaskStatus.QUEUED
        await self.task_queue.put((-task.priority, datetime.now(), task.task_id))

        return True

    async def retry_task(self, task_id: str) -> bool:
        """
        Retry a failed task

        Args:
            task_id: Task to retry

        Returns:
            success: True if retried, False if retry limit exceeded
        """
        task = self.tasks.get(task_id)
        if not task or task.status != AgentTaskStatus.FAILED:
            return False

        if task.retry_count >= task.max_retries:
            return False

        # Increment retry count
        task.retry_count += 1
        task.status = AgentTaskStatus.QUEUED
        task.error = None

        # Re-queue
        await self.task_queue.put((-task.priority, datetime.now(), task.task_id))

        return True

    # ============================================================
    # WORKER POOL
    # ============================================================

    async def start(self):
        """Start background worker pool"""
        if self.running:
            return

        self.running = True

        for i in range(self.num_workers):
            worker = asyncio.create_task(self._worker(i))
            self.workers.append(worker)

        print(f"[BackgroundAgentManager] Started {self.num_workers} workers")

    async def stop(self, graceful: bool = True):
        """
        Stop all workers

        Args:
            graceful: If True, wait for running tasks to complete
        """
        self.running = False

        if graceful:
            # Wait for workers to finish current tasks
            await asyncio.gather(*self.workers, return_exceptions=True)
        else:
            # Cancel all workers immediately
            for worker in self.workers:
                worker.cancel()

        self.workers.clear()
        print("[BackgroundAgentManager] Stopped all workers")

    async def _worker(self, worker_id: int):
        """
        Background worker that processes tasks from queue

        Args:
            worker_id: Worker identifier
        """
        print(f"[Worker {worker_id}] Started")

        while self.running:
            try:
                # Get task from queue (with timeout to check running flag)
                try:
                    _, _, task_id = await asyncio.wait_for(
                        self.task_queue.get(),
                        timeout=1.0
                    )
                except asyncio.TimeoutError:
                    continue

                task = self.tasks.get(task_id)
                if not task or task.status != AgentTaskStatus.QUEUED:
                    continue

                # Execute task
                print(f"[Worker {worker_id}] Executing task {task_id} (agent: {task.agent_id})")
                await self._execute_task(task)

            except Exception as e:
                print(f"[Worker {worker_id}] Error: {e}")

        print(f"[Worker {worker_id}] Stopped")

    async def _execute_task(self, task: AgentTask):
        """
        Execute an agent task

        Args:
            task: Task to execute
        """
        try:
            task.status = AgentTaskStatus.RUNNING
            task.started_at = datetime.now()

            # Get agent instance
            agent = await self._get_agent(task.agent_id)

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

            # Trigger callbacks
            for callback in self.on_task_complete:
                await callback(task)

        except Exception as e:
            task.status = AgentTaskStatus.FAILED
            task.error = str(e)
            task.completed_at = datetime.now()

            # Trigger error callbacks
            for callback in self.on_task_error:
                await callback(task, e)

            # Auto-retry if under limit
            if task.retry_count < task.max_retries:
                print(f"[Task {task.task_id}] Auto-retrying ({task.retry_count + 1}/{task.max_retries})")
                await self.retry_task(task.task_id)

        finally:
            # Persist task state
            if self.task_storage_path:
                self._persist_task(task)

    # ============================================================
    # HELPERS
    # ============================================================

    async def _get_agent(self, agent_id: str):
        """Get agent instance from registry"""
        # Import here to avoid circular dependency
        try:
            from core.orchestration.base_agent import BaseAgent

            # For now, return mock agent for testing
            # In production, get from AgentRegistry
            class MockAgent:
                async def run(self, **kwargs):
                    await asyncio.sleep(0.1)  # Simulate work
                    return {"status": "success", "inputs": kwargs}

                async def resume(self, checkpoint, **kwargs):
                    return await self.run(**kwargs)

            return MockAgent()

        except ImportError:
            return None

    async def _create_checkpoint(self, task: AgentTask) -> Dict[str, Any]:
        """Create checkpoint for task resumption"""
        return {
            "task_id": task.task_id,
            "agent_id": task.agent_id,
            "inputs": task.inputs,
            "partial_outputs": task.outputs,
            "timestamp": datetime.now().isoformat(),
            "retry_count": task.retry_count
        }

    def _persist_task(self, task: AgentTask):
        """Persist task to disk"""
        if not self.task_storage_path:
            return

        self.task_storage_path.mkdir(parents=True, exist_ok=True)
        task_file = self.task_storage_path / f"{task.task_id}.json"

        with open(task_file, 'w') as f:
            json.dump(task.dict(), f, indent=2, default=str)

    def _load_tasks(self):
        """Load persisted tasks from disk"""
        if not self.task_storage_path or not self.task_storage_path.exists():
            return

        for task_file in self.task_storage_path.glob("*.json"):
            try:
                with open(task_file) as f:
                    task_data = json.load(f)
                    task = AgentTask(**task_data)
                    self.tasks[task.task_id] = task
            except Exception as e:
                print(f"Error loading task from {task_file}: {e}")

    # ============================================================
    # METRICS
    # ============================================================

    def get_metrics(self) -> TaskMetrics:
        """Get task execution metrics"""
        tasks = list(self.tasks.values())

        completed = [t for t in tasks if t.status == AgentTaskStatus.COMPLETED]
        avg_duration = sum(t.duration for t in completed if t.duration) / max(len(completed), 1)

        return TaskMetrics(
            total_tasks=len(tasks),
            queued_tasks=sum(1 for t in tasks if t.status == AgentTaskStatus.QUEUED),
            running_tasks=sum(1 for t in tasks if t.status == AgentTaskStatus.RUNNING),
            completed_tasks=len(completed),
            failed_tasks=sum(1 for t in tasks if t.status == AgentTaskStatus.FAILED),
            cancelled_tasks=sum(1 for t in tasks if t.status == AgentTaskStatus.CANCELLED),
            avg_duration_seconds=avg_duration
        )

    def register_callback(
        self,
        event: str,
        callback: Callable
    ):
        """
        Register callback for events

        Args:
            event: 'complete' or 'error'
            callback: Async function to call
        """
        if event == "complete":
            self.on_task_complete.append(callback)
        elif event == "error":
            self.on_task_error.append(callback)
