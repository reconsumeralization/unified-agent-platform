#!/usr/bin/env python3
"""
Tests for Background Agent Manager

Comprehensive test suite covering:
- Task spawning and queuing
- Lifecycle operations (pause/resume/cancel)
- Sub-agent delegation
- Worker pool management
- Persistence and recovery
- Metrics and monitoring
"""

import pytest
import asyncio
import tempfile
from pathlib import Path
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from core.orchestration.background_agent_manager import (
    BackgroundAgentManager,
    AgentTaskStatus,
    TaskPriority,
    AgentTask
)

# ============================================================
# FIXTURES
# ============================================================

@pytest.fixture
async def manager():
    """Create a background agent manager"""
    mgr = BackgroundAgentManager(num_workers=2)
    await mgr.start()
    yield mgr
    await mgr.stop()

@pytest.fixture
async def manager_with_storage():
    """Create manager with persistent storage"""
    with tempfile.TemporaryDirectory() as tmpdir:
        mgr = BackgroundAgentManager(
            num_workers=2,
            task_storage_path=tmpdir
        )
        await mgr.start()
        yield mgr
        await mgr.stop()

# ============================================================
# BASIC FUNCTIONALITY TESTS
# ============================================================

@pytest.mark.asyncio
async def test_spawn_background_agent(manager):
    """Test spawning a background agent task"""
    task_id = await manager.spawn_agent(
        agent_id="test-agent",
        inputs={"target": "example.com"}
    )

    assert task_id is not None
    assert isinstance(task_id, str)

    # Check task was stored
    status = await manager.get_status(task_id)
    assert status is not None
    assert status.agent_id == "test-agent"
    assert status.inputs["target"] == "example.com"
    assert status.status in [AgentTaskStatus.QUEUED, AgentTaskStatus.RUNNING]

@pytest.mark.asyncio
async def test_task_execution_completes(manager):
    """Test that tasks execute and complete successfully"""
    task_id = await manager.spawn_agent(
        agent_id="test-agent",
        inputs={"test": "data"}
    )

    # Wait for completion (max 5 seconds)
    for _ in range(50):
        status = await manager.get_status(task_id)
        if status.status == AgentTaskStatus.COMPLETED:
            break
        await asyncio.sleep(0.1)

    status = await manager.get_status(task_id)
    assert status.status == AgentTaskStatus.COMPLETED
    assert status.outputs is not None
    assert status.started_at is not None
    assert status.completed_at is not None
    assert status.duration is not None
    assert status.duration > 0

@pytest.mark.asyncio
async def test_task_priority_ordering(manager):
    """Test that higher priority tasks execute first"""
    # Spawn low priority task
    low_id = await manager.spawn_agent(
        agent_id="slow-agent",
        inputs={"priority": "low"},
        priority=TaskPriority.LOW
    )

    # Spawn high priority task
    high_id = await manager.spawn_agent(
        agent_id="fast-agent",
        inputs={"priority": "high"},
        priority=TaskPriority.HIGH
    )

    # Wait for completion
    await asyncio.sleep(1)

    low_status = await manager.get_status(low_id)
    high_status = await manager.get_status(high_id)

    # High priority should complete first
    # (or at minimum, should have started first)
    if low_status.started_at and high_status.started_at:
        assert high_status.started_at <= low_status.started_at

# ============================================================
# LIFECYCLE OPERATIONS
# ============================================================

@pytest.mark.asyncio
async def test_cancel_queued_task(manager):
    """Test cancelling a queued task"""
    task_id = await manager.spawn_agent(
        agent_id="test-agent",
        inputs={}
    )

    # Cancel immediately (while likely still queued)
    cancelled = await manager.cancel_task(task_id, reason="Test cancellation")
    assert cancelled == True

    status = await manager.get_status(task_id)
    assert status.status == AgentTaskStatus.CANCELLED
    assert "Test cancellation" in status.metadata.get("cancellation_reason", "")

@pytest.mark.asyncio
async def test_pause_and_resume_task(manager):
    """Test pausing and resuming a running task"""
    task_id = await manager.spawn_agent(
        agent_id="long-task",
        inputs={"duration": 10}
    )

    # Wait for task to start
    for _ in range(10):
        status = await manager.get_status(task_id)
        if status.status == AgentTaskStatus.RUNNING:
            break
        await asyncio.sleep(0.1)

    # Pause the task
    paused = await manager.pause_task(task_id)
    assert paused == True

    status = await manager.get_status(task_id)
    assert status.status == AgentTaskStatus.PAUSED
    assert status.checkpoint is not None
    assert status.paused_at is not None

    # Resume the task
    resumed = await manager.resume_task(task_id)
    assert resumed == True

    status = await manager.get_status(task_id)
    assert status.status == AgentTaskStatus.QUEUED

@pytest.mark.asyncio
async def test_retry_failed_task(manager):
    """Test retrying a failed task"""
    # This would need a failing agent in production
    # For now, manually set task to failed state
    task_id = await manager.spawn_agent(
        agent_id="failing-agent",
        inputs={}
    )

    # Wait a bit
    await asyncio.sleep(0.5)

    # Manually set to failed for testing
    task = await manager.get_status(task_id)
    task.status = AgentTaskStatus.FAILED
    task.error = "Test error"

    # Retry
    retried = await manager.retry_task(task_id)
    assert retried == True

    status = await manager.get_status(task_id)
    assert status.retry_count == 1
    assert status.status == AgentTaskStatus.QUEUED

# ============================================================
# SUB-AGENT DELEGATION
# ============================================================

@pytest.mark.asyncio
async def test_sub_agent_delegation(manager):
    """Test parent-child task relationships"""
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

    # Verify parent-child relationships
    child1 = await manager.get_status(child1_id)
    child2 = await manager.get_status(child2_id)

    assert child1.parent_task_id == parent_id
    assert child2.parent_task_id == parent_id

@pytest.mark.asyncio
async def test_task_tree_structure(manager):
    """Test getting full task tree"""
    # Create task hierarchy:
    # root
    #   ├─ child1
    #   │   └─ grandchild1
    #   └─ child2

    root_id = await manager.spawn_agent(agent_id="root", inputs={})

    child1_id = await manager.spawn_agent(
        agent_id="child",
        inputs={},
        parent_task_id=root_id
    )

    child2_id = await manager.spawn_agent(
        agent_id="child",
        inputs={},
        parent_task_id=root_id
    )

    grandchild1_id = await manager.spawn_agent(
        agent_id="grandchild",
        inputs={},
        parent_task_id=child1_id
    )

    # Get task tree
    tree = await manager.get_task_tree(root_id)

    assert root_id in tree
    assert set(tree[root_id]) == {child1_id, child2_id}
    assert tree[child1_id] == [grandchild1_id]
    assert tree[child2_id] == []

# ============================================================
# TASK LISTING & FILTERING
# ============================================================

@pytest.mark.asyncio
async def test_list_all_tasks(manager):
    """Test listing all tasks"""
    # Spawn multiple tasks
    task_ids = []
    for i in range(5):
        task_id = await manager.spawn_agent(
            agent_id=f"agent-{i}",
            inputs={"index": i}
        )
        task_ids.append(task_id)

    # List all tasks
    all_tasks = await manager.list_tasks()
    assert len(all_tasks) >= 5

    # Verify all our tasks are present
    all_task_ids = {t.task_id for t in all_tasks}
    for task_id in task_ids:
        assert task_id in all_task_ids

@pytest.mark.asyncio
async def test_filter_tasks_by_status(manager):
    """Test filtering tasks by status"""
    # Spawn and immediately cancel a task
    cancelled_id = await manager.spawn_agent(agent_id="test", inputs={})
    await manager.cancel_task(cancelled_id)

    # List cancelled tasks
    cancelled_tasks = await manager.list_tasks(status=AgentTaskStatus.CANCELLED)

    cancelled_ids = {t.task_id for t in cancelled_tasks}
    assert cancelled_id in cancelled_ids

@pytest.mark.asyncio
async def test_filter_tasks_by_agent(manager):
    """Test filtering tasks by agent ID"""
    # Spawn tasks for different agents
    await manager.spawn_agent(agent_id="agent-A", inputs={})
    await manager.spawn_agent(agent_id="agent-A", inputs={})
    await manager.spawn_agent(agent_id="agent-B", inputs={})

    # Filter by agent A
    agent_a_tasks = await manager.list_tasks(agent_id="agent-A")

    assert len(agent_a_tasks) >= 2
    assert all(t.agent_id == "agent-A" for t in agent_a_tasks)

# ============================================================
# PERSISTENCE
# ============================================================

@pytest.mark.asyncio
async def test_task_persistence(manager_with_storage):
    """Test that tasks are persisted to disk"""
    task_id = await manager_with_storage.spawn_agent(
        agent_id="persistent-agent",
        inputs={"data": "test"}
    )

    # Wait for completion
    await asyncio.sleep(0.5)

    # Check file exists
    task_file = Path(manager_with_storage.task_storage_path) / f"{task_id}.json"
    assert task_file.exists()

@pytest.mark.asyncio
async def test_load_persisted_tasks():
    """Test loading tasks from disk on restart"""
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create manager and spawn tasks
        mgr1 = BackgroundAgentManager(task_storage_path=tmpdir)
        await mgr1.start()

        task_id = await mgr1.spawn_agent(agent_id="test", inputs={})
        await asyncio.sleep(0.5)
        await mgr1.stop()

        # Create new manager with same storage
        mgr2 = BackgroundAgentManager(task_storage_path=tmpdir)

        # Task should be loaded
        loaded_task = await mgr2.get_status(task_id)
        assert loaded_task is not None
        assert loaded_task.task_id == task_id

# ============================================================
# METRICS
# ============================================================

@pytest.mark.asyncio
async def test_get_metrics(manager):
    """Test getting task execution metrics"""
    # Spawn several tasks
    for i in range(3):
        await manager.spawn_agent(agent_id=f"agent-{i}", inputs={})

    # Wait for completion
    await asyncio.sleep(1)

    metrics = manager.get_metrics()

    assert metrics.total_tasks >= 3
    assert metrics.completed_tasks >= 0
    assert metrics.avg_duration_seconds >= 0

# ============================================================
# CALLBACKS
# ============================================================

@pytest.mark.asyncio
async def test_task_completion_callback(manager):
    """Test callback on task completion"""
    completed_tasks = []

    async def on_complete(task):
        completed_tasks.append(task.task_id)

    manager.register_callback("complete", on_complete)

    task_id = await manager.spawn_agent(agent_id="test", inputs={})

    # Wait for completion
    await asyncio.sleep(1)

    assert task_id in completed_tasks

# ============================================================
# EDGE CASES
# ============================================================

@pytest.mark.asyncio
async def test_cancel_already_completed_task(manager):
    """Test that you cannot cancel a completed task"""
    task_id = await manager.spawn_agent(agent_id="fast-agent", inputs={})

    # Wait for completion
    await asyncio.sleep(1)

    # Try to cancel
    cancelled = await manager.cancel_task(task_id)

    # Should fail (already completed)
    status = await manager.get_status(task_id)
    if status.status == AgentTaskStatus.COMPLETED:
        assert cancelled == False

@pytest.mark.asyncio
async def test_pause_non_running_task(manager):
    """Test that you can only pause running tasks"""
    task_id = await manager.spawn_agent(agent_id="test", inputs={})

    # Try to pause while queued
    # (This might work if it starts quickly, but should generally fail)
    paused = await manager.pause_task(task_id)

    status = await manager.get_status(task_id)
    if status.status == AgentTaskStatus.QUEUED:
        assert paused == False

@pytest.mark.asyncio
async def test_multiple_workers_parallel_execution(manager):
    """Test that multiple workers can execute tasks in parallel"""
    # Spawn more tasks than workers
    task_ids = []
    for i in range(10):
        task_id = await manager.spawn_agent(
            agent_id=f"concurrent-agent-{i}",
            inputs={}
        )
        task_ids.append(task_id)

    # Wait for all to complete
    for _ in range(100):  # Max 10 seconds
        statuses = [await manager.get_status(tid) for tid in task_ids]
        if all(s.status == AgentTaskStatus.COMPLETED for s in statuses):
            break
        await asyncio.sleep(0.1)

    # All should complete
    statuses = [await manager.get_status(tid) for tid in task_ids]
    completed_count = sum(1 for s in statuses if s.status == AgentTaskStatus.COMPLETED)

    assert completed_count == len(task_ids)

# ============================================================
# RUN TESTS
# ============================================================

if __name__ == "__main__":
    # Run pytest with verbose output
    pytest.main([__file__, "-v", "--tb=short"])
