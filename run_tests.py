#!/usr/bin/env python3
"""
Custom test runner for Background Agent Manager
Avoids pytest/langsmith compatibility issues
"""

import asyncio
import sys
import traceback
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.orchestration.background_agent_manager import (
    BackgroundAgentManager,
    AgentTaskStatus,
    TaskPriority
)
import tempfile


class TestRunner:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []

    def test(self, name):
        """Decorator for test functions"""
        def decorator(func):
            async def wrapper():
                try:
                    print(f"\n> Running: {name}")
                    await func()
                    print(f"  [PASS] {name}")
                    self.passed += 1
                except AssertionError as e:
                    print(f"  [FAIL] {name}")
                    print(f"     {str(e)}")
                    self.failed += 1
                    self.errors.append((name, str(e)))
                except Exception as e:
                    print(f"  [ERROR] {name}")
                    print(f"     {str(e)}")
                    traceback.print_exc()
                    self.failed += 1
                    self.errors.append((name, str(e)))

            return wrapper
        return decorator

    def summary(self):
        print("\n" + "="*60)
        print(f"Test Results: {self.passed} passed, {self.failed} failed")
        print("="*60)

        if self.errors:
            print("\nFailed Tests:")
            for name, error in self.errors:
                print(f"  • {name}: {error}")

        return self.failed == 0


# Initialize test runner
runner = TestRunner()


# ============================================================
# FIXTURES
# ============================================================

async def create_manager():
    """Create a background agent manager"""
    mgr = BackgroundAgentManager(num_workers=2)
    await mgr.start()
    return mgr

async def cleanup_manager(mgr):
    """Cleanup manager"""
    await mgr.stop()


# ============================================================
# TESTS
# ============================================================

@runner.test("test_spawn_background_agent")
async def test_spawn_background_agent():
    """Test spawning a background agent task"""
    mgr = await create_manager()
    try:
        task_id = await mgr.spawn_agent(
            agent_id="test-agent",
            inputs={"target": "example.com"}
        )

        assert task_id is not None, "Task ID should not be None"
        assert isinstance(task_id, str), "Task ID should be a string"

        # Check task was stored
        status = await mgr.get_status(task_id)
        assert status is not None, "Status should not be None"
        assert status.agent_id == "test-agent", f"Expected agent_id 'test-agent', got '{status.agent_id}'"
        assert status.inputs["target"] == "example.com", "Input target should match"
        assert status.status in [AgentTaskStatus.QUEUED, AgentTaskStatus.RUNNING], \
            f"Status should be QUEUED or RUNNING, got {status.status}"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_task_execution_completes")
async def test_task_execution_completes():
    """Test that tasks execute and complete successfully"""
    mgr = await create_manager()
    try:
        task_id = await mgr.spawn_agent(
            agent_id="test-agent",
            inputs={"test": "data"}
        )

        # Wait for completion (max 5 seconds)
        for _ in range(50):
            status = await mgr.get_status(task_id)
            if status.status == AgentTaskStatus.COMPLETED:
                break
            await asyncio.sleep(0.1)

        status = await mgr.get_status(task_id)
        assert status.status == AgentTaskStatus.COMPLETED, \
            f"Expected COMPLETED, got {status.status}"
        assert status.outputs is not None, "Outputs should not be None"
        assert status.started_at is not None, "Started timestamp should be set"
        assert status.completed_at is not None, "Completed timestamp should be set"
        assert status.duration is not None, "Duration should be calculated"
        assert status.duration > 0, "Duration should be positive"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_cancel_queued_task")
async def test_cancel_queued_task():
    """Test cancelling a queued task"""
    mgr = await create_manager()
    try:
        task_id = await mgr.spawn_agent(
            agent_id="test-agent",
            inputs={}
        )

        # Cancel immediately (while likely still queued)
        cancelled = await mgr.cancel_task(task_id, reason="Test cancellation")
        assert cancelled == True, "Task should be cancelled successfully"

        status = await mgr.get_status(task_id)
        assert status.status == AgentTaskStatus.CANCELLED, \
            f"Expected CANCELLED, got {status.status}"
        assert "Test cancellation" in status.metadata.get("cancellation_reason", ""), \
            "Cancellation reason should be stored"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_sub_agent_delegation")
async def test_sub_agent_delegation():
    """Test parent-child task relationships"""
    mgr = await create_manager()
    try:
        # Spawn parent task
        parent_id = await mgr.spawn_agent(
            agent_id="parent-agent",
            inputs={"subtasks": ["task1", "task2"]}
        )

        # Spawn child tasks
        child1_id = await mgr.spawn_agent(
            agent_id="child-agent",
            inputs={"task": "task1"},
            parent_task_id=parent_id
        )

        child2_id = await mgr.spawn_agent(
            agent_id="child-agent",
            inputs={"task": "task2"},
            parent_task_id=parent_id
        )

        # Verify parent-child relationships
        child1 = await mgr.get_status(child1_id)
        child2 = await mgr.get_status(child2_id)

        assert child1.parent_task_id == parent_id, \
            f"Child1 parent should be {parent_id}, got {child1.parent_task_id}"
        assert child2.parent_task_id == parent_id, \
            f"Child2 parent should be {parent_id}, got {child2.parent_task_id}"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_task_tree_structure")
async def test_task_tree_structure():
    """Test getting full task tree"""
    mgr = await create_manager()
    try:
        # Create task hierarchy:
        # root
        #   ├─ child1
        #   │   └─ grandchild1
        #   └─ child2

        root_id = await mgr.spawn_agent(agent_id="root", inputs={})

        child1_id = await mgr.spawn_agent(
            agent_id="child",
            inputs={},
            parent_task_id=root_id
        )

        child2_id = await mgr.spawn_agent(
            agent_id="child",
            inputs={},
            parent_task_id=root_id
        )

        grandchild1_id = await mgr.spawn_agent(
            agent_id="grandchild",
            inputs={},
            parent_task_id=child1_id
        )

        # Get task tree
        tree = await mgr.get_task_tree(root_id)

        assert root_id in tree, "Root should be in tree"
        assert set(tree[root_id]) == {child1_id, child2_id}, \
            f"Root children should be {{{child1_id}, {child2_id}}}, got {tree[root_id]}"
        assert tree[child1_id] == [grandchild1_id], \
            f"Child1 children should be [{grandchild1_id}], got {tree[child1_id]}"
        assert tree[child2_id] == [], \
            f"Child2 should have no children, got {tree[child2_id]}"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_list_all_tasks")
async def test_list_all_tasks():
    """Test listing all tasks"""
    mgr = await create_manager()
    try:
        # Spawn multiple tasks
        task_ids = []
        for i in range(5):
            task_id = await mgr.spawn_agent(
                agent_id=f"agent-{i}",
                inputs={"index": i}
            )
            task_ids.append(task_id)

        # List all tasks
        all_tasks = await mgr.list_tasks()
        assert len(all_tasks) >= 5, \
            f"Expected at least 5 tasks, got {len(all_tasks)}"

        # Verify all our tasks are present
        all_task_ids = {t.task_id for t in all_tasks}
        for task_id in task_ids:
            assert task_id in all_task_ids, \
                f"Task {task_id} should be in list"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_filter_tasks_by_status")
async def test_filter_tasks_by_status():
    """Test filtering tasks by status"""
    mgr = await create_manager()
    try:
        # Spawn and immediately cancel a task
        cancelled_id = await mgr.spawn_agent(agent_id="test", inputs={})
        await mgr.cancel_task(cancelled_id)

        # List cancelled tasks
        cancelled_tasks = await mgr.list_tasks(status=AgentTaskStatus.CANCELLED)

        cancelled_ids = {t.task_id for t in cancelled_tasks}
        assert cancelled_id in cancelled_ids, \
            f"Cancelled task {cancelled_id} should be in filtered list"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_filter_tasks_by_agent")
async def test_filter_tasks_by_agent():
    """Test filtering tasks by agent ID"""
    mgr = await create_manager()
    try:
        # Spawn tasks for different agents
        await mgr.spawn_agent(agent_id="agent-A", inputs={})
        await mgr.spawn_agent(agent_id="agent-A", inputs={})
        await mgr.spawn_agent(agent_id="agent-B", inputs={})

        # Filter by agent A
        agent_a_tasks = await mgr.list_tasks(agent_id="agent-A")

        assert len(agent_a_tasks) >= 2, \
            f"Expected at least 2 agent-A tasks, got {len(agent_a_tasks)}"
        assert all(t.agent_id == "agent-A" for t in agent_a_tasks), \
            "All tasks should have agent_id 'agent-A'"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_get_metrics")
async def test_get_metrics():
    """Test getting task execution metrics"""
    mgr = await create_manager()
    try:
        # Spawn several tasks
        for i in range(3):
            await mgr.spawn_agent(agent_id=f"agent-{i}", inputs={})

        # Wait for completion
        await asyncio.sleep(1)

        metrics = mgr.get_metrics()

        assert metrics.total_tasks >= 3, \
            f"Expected at least 3 total tasks, got {metrics.total_tasks}"
        assert metrics.completed_tasks >= 0, \
            "Completed tasks should be non-negative"
        assert metrics.avg_duration_seconds >= 0, \
            "Average duration should be non-negative"
    finally:
        await cleanup_manager(mgr)


@runner.test("test_multiple_workers_parallel_execution")
async def test_multiple_workers_parallel_execution():
    """Test that multiple workers can execute tasks in parallel"""
    mgr = await create_manager()
    try:
        # Spawn more tasks than workers
        task_ids = []
        for i in range(10):
            task_id = await mgr.spawn_agent(
                agent_id=f"concurrent-agent-{i}",
                inputs={}
            )
            task_ids.append(task_id)

        # Wait for all to complete
        for _ in range(100):  # Max 10 seconds
            statuses = [await mgr.get_status(tid) for tid in task_ids]
            if all(s.status == AgentTaskStatus.COMPLETED for s in statuses):
                break
            await asyncio.sleep(0.1)

        # All should complete
        statuses = [await mgr.get_status(tid) for tid in task_ids]
        completed_count = sum(1 for s in statuses if s.status == AgentTaskStatus.COMPLETED)

        assert completed_count == len(task_ids), \
            f"Expected all {len(task_ids)} tasks to complete, got {completed_count}"
    finally:
        await cleanup_manager(mgr)


# ============================================================
# RUN ALL TESTS
# ============================================================

async def run_all_tests():
    """Run all tests"""
    print("="*60)
    print("Background Agent Manager Test Suite")
    print("="*60)

    # Run all test functions
    await test_spawn_background_agent()
    await test_task_execution_completes()
    await test_cancel_queued_task()
    await test_sub_agent_delegation()
    await test_task_tree_structure()
    await test_list_all_tasks()
    await test_filter_tasks_by_status()
    await test_filter_tasks_by_agent()
    await test_get_metrics()
    await test_multiple_workers_parallel_execution()

    # Print summary
    success = runner.summary()
    return 0 if success else 1


if __name__ == "__main__":
    exit_code = asyncio.run(run_all_tests())
    sys.exit(exit_code)
