#!/usr/bin/env python3
"""
Parallel Tool Execution Framework
==================================

Implements efficient parallel execution of multiple tools with:
- Dependency analysis and resolution
- Async/concurrent execution
- Result aggregation and fusion
- Error handling and timeouts
- Resource management

Key Features:
- Automatic dependency detection
- DAG-based execution planning
- Thread and process pool support
- Result caching
- Priority-based scheduling

Author: Unified Agent Platform
Date: October 21, 2025
Version: 1.0.0
"""

import asyncio
import concurrent.futures
from typing import Dict, List, Optional, Any, Callable, Set, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import time
import hashlib
import json


# ============================================================
# DATA STRUCTURES
# ============================================================

class ExecutionMode(str, Enum):
    """Execution modes for tools"""
    ASYNC = "async"  # asyncio
    THREAD = "thread"  # ThreadPoolExecutor
    PROCESS = "process"  # ProcessPoolExecutor
    SEQUENTIAL = "sequential"  # Sequential execution


class ToolStatus(str, Enum):
    """Status of tool execution"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


@dataclass
class ToolCall:
    """Single tool call specification"""
    tool_id: str
    tool_name: str
    tool_func: Callable
    args: Dict[str, Any] = field(default_factory=dict)
    kwargs: Dict[str, Any] = field(default_factory=dict)
    depends_on: Set[str] = field(default_factory=set)
    priority: int = 0  # Higher = more important
    timeout: Optional[float] = None
    mode: ExecutionMode = ExecutionMode.ASYNC


@dataclass
class ToolResult:
    """Result of tool execution"""
    tool_id: str
    tool_name: str
    status: ToolStatus
    result: Any = None
    error: Optional[str] = None
    execution_time: float = 0.0
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionPlan:
    """Plan for parallel tool execution"""
    layers: List[List[ToolCall]]  # DAG layers for execution
    total_tools: int
    estimated_time: float
    parallelism_factor: float  # How much parallelism possible


# ============================================================
# DEPENDENCY ANALYZER
# ============================================================

class DependencyAnalyzer:
    """Analyzes tool dependencies and creates execution plan"""

    @staticmethod
    def analyze_dependencies(tool_calls: List[ToolCall]) -> ExecutionPlan:
        """
        Analyze dependencies and create layered execution plan

        Args:
            tool_calls: List of tool calls with dependencies

        Returns:
            ExecutionPlan with layers for parallel execution
        """
        # Build dependency graph
        graph = {tc.tool_id: tc.depends_on for tc in tool_calls}
        tool_map = {tc.tool_id: tc for tc in tool_calls}

        # Topological sort to create layers
        layers = []
        remaining = set(tc.tool_id for tc in tool_calls)
        completed = set()

        while remaining:
            # Find tools with no unmet dependencies
            current_layer = []
            for tool_id in list(remaining):
                dependencies = graph[tool_id]
                if dependencies.issubset(completed):
                    current_layer.append(tool_map[tool_id])
                    remaining.remove(tool_id)

            if not current_layer:
                # Circular dependency detected
                raise ValueError(f"Circular dependency detected in tools: {remaining}")

            # Sort layer by priority
            current_layer.sort(key=lambda tc: tc.priority, reverse=True)
            layers.append(current_layer)

            # Mark layer as completed
            completed.update(tc.tool_id for tc in current_layer)

        # Calculate metrics
        total_tools = len(tool_calls)
        max_layer_size = max(len(layer) for layer in layers) if layers else 0
        parallelism_factor = total_tools / len(layers) if layers else 1.0

        # Estimate execution time (simplified)
        estimated_time = len(layers) * 1.0  # Assume 1 second per layer

        return ExecutionPlan(
            layers=layers,
            total_tools=total_tools,
            estimated_time=estimated_time,
            parallelism_factor=parallelism_factor
        )


# ============================================================
# PARALLEL EXECUTOR
# ============================================================

class ParallelToolExecutor:
    """
    Executes multiple tools in parallel with dependency resolution

    Features:
    - Automatic dependency management
    - Multiple execution modes
    - Result caching
    - Error handling
    - Resource limits
    """

    def __init__(
        self,
        max_workers: int = 10,
        max_threads: int = 10,
        max_processes: int = 4,
        enable_cache: bool = True,
        default_timeout: float = 60.0
    ):
        """
        Initialize parallel executor

        Args:
            max_workers: Max concurrent async tasks
            max_threads: Max threads for ThreadPoolExecutor
            max_processes: Max processes for ProcessPoolExecutor
            enable_cache: Enable result caching
            default_timeout: Default timeout for tool execution (seconds)
        """
        self.max_workers = max_workers
        self.max_threads = max_threads
        self.max_processes = max_processes
        self.enable_cache = enable_cache
        self.default_timeout = default_timeout

        # Executors
        self.thread_executor = concurrent.futures.ThreadPoolExecutor(max_workers=max_threads)
        self.process_executor = concurrent.futures.ProcessPoolExecutor(max_workers=max_processes)

        # Cache
        self.cache: Dict[str, ToolResult] = {}

        # Statistics
        self.total_executions = 0
        self.cache_hits = 0
        self.total_execution_time = 0.0

    async def execute_parallel(
        self,
        tool_calls: List[ToolCall],
        aggregate_results: bool = True
    ) -> Dict[str, ToolResult]:
        """
        Execute multiple tools in parallel with dependency resolution

        Args:
            tool_calls: List of tool calls to execute
            aggregate_results: Whether to aggregate results

        Returns:
            Dictionary mapping tool_id to ToolResult
        """
        self.total_executions += 1

        # Analyze dependencies and create execution plan
        plan = DependencyAnalyzer.analyze_dependencies(tool_calls)

        print(f"Execution Plan: {len(plan.layers)} layers, {plan.parallelism_factor:.1f}x parallelism")

        # Execute layer by layer
        results: Dict[str, ToolResult] = {}
        start_time = time.time()

        for layer_idx, layer in enumerate(plan.layers):
            print(f"Executing layer {layer_idx + 1}/{len(plan.layers)} with {len(layer)} tools")

            # Execute all tools in layer concurrently
            layer_results = await self._execute_layer(layer, results)
            results.update(layer_results)

        execution_time = time.time() - start_time
        self.total_execution_time += execution_time

        print(f"Parallel execution completed in {execution_time:.2f}s")

        return results

    async def _execute_layer(
        self,
        layer: List[ToolCall],
        previous_results: Dict[str, ToolResult]
    ) -> Dict[str, ToolResult]:
        """Execute all tools in a single layer concurrently"""
        # Create tasks for all tools in layer
        tasks = []
        for tool_call in layer:
            task = self._execute_single_tool(tool_call, previous_results)
            tasks.append((tool_call.tool_id, task))

        # Wait for all tasks to complete
        results = {}
        completed_tasks = await asyncio.gather(*[task for _, task in tasks], return_exceptions=True)

        for (tool_id, _), result in zip(tasks, completed_tasks):
            if isinstance(result, Exception):
                # Handle exception
                results[tool_id] = ToolResult(
                    tool_id=tool_id,
                    tool_name=layer[0].tool_name,  # Get from original
                    status=ToolStatus.FAILED,
                    error=str(result)
                )
            else:
                results[tool_id] = result

        return results

    async def _execute_single_tool(
        self,
        tool_call: ToolCall,
        previous_results: Dict[str, ToolResult]
    ) -> ToolResult:
        """Execute a single tool"""
        start_time = datetime.now()

        # Check cache
        cache_key = self._get_cache_key(tool_call)
        if self.enable_cache and cache_key in self.cache:
            self.cache_hits += 1
            cached_result = self.cache[cache_key]
            print(f"  Cache hit for {tool_call.tool_name}")
            return cached_result

        # Prepare arguments (inject dependencies)
        args = tool_call.args.copy()
        kwargs = tool_call.kwargs.copy()

        # Inject dependency results
        for dep_id in tool_call.depends_on:
            if dep_id in previous_results:
                kwargs[f"dep_{dep_id}"] = previous_results[dep_id].result

        # Execute based on mode
        timeout = tool_call.timeout or self.default_timeout

        try:
            if tool_call.mode == ExecutionMode.ASYNC:
                result = await self._execute_async(tool_call.tool_func, args, kwargs, timeout)
            elif tool_call.mode == ExecutionMode.THREAD:
                result = await self._execute_thread(tool_call.tool_func, args, kwargs, timeout)
            elif tool_call.mode == ExecutionMode.PROCESS:
                result = await self._execute_process(tool_call.tool_func, args, kwargs, timeout)
            else:  # SEQUENTIAL
                result = await self._execute_sequential(tool_call.tool_func, args, kwargs, timeout)

            end_time = datetime.now()
            execution_time = (end_time - start_time).total_seconds()

            tool_result = ToolResult(
                tool_id=tool_call.tool_id,
                tool_name=tool_call.tool_name,
                status=ToolStatus.COMPLETED,
                result=result,
                execution_time=execution_time,
                start_time=start_time,
                end_time=end_time
            )

            # Cache result
            if self.enable_cache:
                self.cache[cache_key] = tool_result

            return tool_result

        except asyncio.TimeoutError:
            return ToolResult(
                tool_id=tool_call.tool_id,
                tool_name=tool_call.tool_name,
                status=ToolStatus.TIMEOUT,
                error=f"Execution exceeded timeout of {timeout}s",
                start_time=start_time,
                end_time=datetime.now()
            )

        except Exception as e:
            return ToolResult(
                tool_id=tool_call.tool_id,
                tool_name=tool_call.tool_name,
                status=ToolStatus.FAILED,
                error=str(e),
                start_time=start_time,
                end_time=datetime.now()
            )

    async def _execute_async(
        self,
        func: Callable,
        args: Dict,
        kwargs: Dict,
        timeout: float
    ) -> Any:
        """Execute async function"""
        if asyncio.iscoroutinefunction(func):
            return await asyncio.wait_for(func(**kwargs), timeout=timeout)
        else:
            # Wrap sync function in async
            loop = asyncio.get_event_loop()
            return await asyncio.wait_for(
                loop.run_in_executor(None, lambda: func(**kwargs)),
                timeout=timeout
            )

    async def _execute_thread(
        self,
        func: Callable,
        args: Dict,
        kwargs: Dict,
        timeout: float
    ) -> Any:
        """Execute function in thread pool"""
        loop = asyncio.get_event_loop()
        future = self.thread_executor.submit(func, **kwargs)
        return await asyncio.wait_for(
            loop.run_in_executor(None, future.result),
            timeout=timeout
        )

    async def _execute_process(
        self,
        func: Callable,
        args: Dict,
        kwargs: Dict,
        timeout: float
    ) -> Any:
        """Execute function in process pool"""
        loop = asyncio.get_event_loop()
        future = self.process_executor.submit(func, **kwargs)
        return await asyncio.wait_for(
            loop.run_in_executor(None, future.result),
            timeout=timeout
        )

    async def _execute_sequential(
        self,
        func: Callable,
        args: Dict,
        kwargs: Dict,
        timeout: float
    ) -> Any:
        """Execute function sequentially (blocking)"""
        return await asyncio.wait_for(
            asyncio.get_event_loop().run_in_executor(None, lambda: func(**kwargs)),
            timeout=timeout
        )

    def _get_cache_key(self, tool_call: ToolCall) -> str:
        """Generate cache key for tool call"""
        # Create deterministic hash of tool + args
        key_data = {
            "tool": tool_call.tool_name,
            "args": tool_call.args,
            "kwargs": {k: v for k, v in tool_call.kwargs.items() if not k.startswith("dep_")}
        }
        key_str = json.dumps(key_data, sort_keys=True)
        return hashlib.sha256(key_str.encode()).hexdigest()[:16]

    def clear_cache(self):
        """Clear result cache"""
        self.cache.clear()

    def get_statistics(self) -> Dict[str, Any]:
        """Get execution statistics"""
        cache_hit_rate = self.cache_hits / self.total_executions if self.total_executions > 0 else 0
        avg_execution_time = self.total_execution_time / self.total_executions if self.total_executions > 0 else 0

        return {
            "total_executions": self.total_executions,
            "cache_hits": self.cache_hits,
            "cache_hit_rate": cache_hit_rate,
            "total_execution_time": self.total_execution_time,
            "avg_execution_time": avg_execution_time,
            "cache_size": len(self.cache)
        }

    def shutdown(self):
        """Shutdown executors"""
        self.thread_executor.shutdown(wait=True)
        self.process_executor.shutdown(wait=True)


# ============================================================
# RESULT AGGREGATOR
# ============================================================

class ResultAggregator:
    """Aggregates and fuses results from multiple tools"""

    @staticmethod
    def aggregate_results(
        results: Dict[str, ToolResult],
        aggregation_strategy: str = "union"
    ) -> Any:
        """
        Aggregate results from multiple tools

        Args:
            results: Dictionary of tool results
            aggregation_strategy: Strategy for aggregation
                - "union": Combine all results
                - "intersection": Only common results
                - "vote": Majority vote
                - "weighted": Weighted combination

        Returns:
            Aggregated result
        """
        successful_results = [
            r.result for r in results.values()
            if r.status == ToolStatus.COMPLETED and r.result is not None
        ]

        if not successful_results:
            return None

        if aggregation_strategy == "union":
            return ResultAggregator._aggregate_union(successful_results)
        elif aggregation_strategy == "intersection":
            return ResultAggregator._aggregate_intersection(successful_results)
        elif aggregation_strategy == "vote":
            return ResultAggregator._aggregate_vote(successful_results)
        elif aggregation_strategy == "weighted":
            return ResultAggregator._aggregate_weighted(successful_results, results)
        else:
            # Default: return first result
            return successful_results[0]

    @staticmethod
    def _aggregate_union(results: List[Any]) -> Any:
        """Combine all results (union)"""
        if isinstance(results[0], (list, set)):
            combined = set()
            for result in results:
                if isinstance(result, (list, set)):
                    combined.update(result)
            return list(combined)
        elif isinstance(results[0], dict):
            combined = {}
            for result in results:
                if isinstance(result, dict):
                    combined.update(result)
            return combined
        else:
            return results

    @staticmethod
    def _aggregate_intersection(results: List[Any]) -> Any:
        """Keep only common results (intersection)"""
        if isinstance(results[0], (list, set)):
            common = set(results[0])
            for result in results[1:]:
                if isinstance(result, (list, set)):
                    common.intersection_update(result)
            return list(common)
        else:
            # For non-collections, return most common
            from collections import Counter
            counter = Counter(results)
            return counter.most_common(1)[0][0]

    @staticmethod
    def _aggregate_vote(results: List[Any]) -> Any:
        """Majority vote on results"""
        from collections import Counter
        counter = Counter(str(r) for r in results)  # Convert to string for hashability
        most_common = counter.most_common(1)[0][0]

        # Try to convert back to original type
        for result in results:
            if str(result) == most_common:
                return result

        return most_common

    @staticmethod
    def _aggregate_weighted(results: List[Any], tool_results: Dict[str, ToolResult]) -> Any:
        """Weighted aggregation based on execution time/confidence"""
        # Weight by inverse of execution time (faster = more weight)
        weighted_results = []
        for tool_id, tool_result in tool_results.items():
            if tool_result.status == ToolStatus.COMPLETED and tool_result.result is not None:
                weight = 1.0 / (tool_result.execution_time + 0.1)  # Avoid division by zero
                weighted_results.append((tool_result.result, weight))

        if not weighted_results:
            return None

        # For now, return result with highest weight
        weighted_results.sort(key=lambda x: x[1], reverse=True)
        return weighted_results[0][0]


# ============================================================
# EXAMPLE USAGE
# ============================================================

# Example tool functions
async def search_tool(query: str) -> List[str]:
    """Example search tool"""
    await asyncio.sleep(0.5)  # Simulate API call
    return [f"Result 1 for {query}", f"Result 2 for {query}"]


async def analyze_tool(data: List[str]) -> Dict[str, int]:
    """Example analysis tool"""
    await asyncio.sleep(0.3)
    return {"count": len(data), "total_chars": sum(len(d) for d in data)}


async def summarize_tool(analysis: Dict) -> str:
    """Example summarization tool"""
    await asyncio.sleep(0.2)
    return f"Found {analysis.get('count', 0)} items with {analysis.get('total_chars', 0)} total characters"


async def main():
    """Example parallel tool execution"""
    print("="*70)
    print("PARALLEL TOOL EXECUTOR - DEPENDENCY-AWARE EXECUTION")
    print("="*70)

    # Create executor
    executor = ParallelToolExecutor(
        max_workers=10,
        enable_cache=True
    )

    # Define tool calls with dependencies
    tool_calls = [
        ToolCall(
            tool_id="search_1",
            tool_name="search",
            tool_func=search_tool,
            kwargs={"query": "artificial intelligence"},
            priority=10
        ),
        ToolCall(
            tool_id="search_2",
            tool_name="search",
            tool_func=search_tool,
            kwargs={"query": "machine learning"},
            priority=10
        ),
        ToolCall(
            tool_id="analyze_1",
            tool_name="analyze",
            tool_func=analyze_tool,
            kwargs={},
            depends_on={"search_1"},  # Depends on search_1
            priority=5
        ),
        ToolCall(
            tool_id="analyze_2",
            tool_name="analyze",
            tool_func=analyze_tool,
            kwargs={},
            depends_on={"search_2"},  # Depends on search_2
            priority=5
        ),
        ToolCall(
            tool_id="summarize",
            tool_name="summarize",
            tool_func=summarize_tool,
            kwargs={},
            depends_on={"analyze_1", "analyze_2"},  # Depends on both analyses
            priority=1
        )
    ]

    # Execute in parallel
    results = await executor.execute_parallel(tool_calls)

    # Print results
    print("\n[Results]")
    for tool_id, result in results.items():
        print(f"\n{tool_id}:")
        print(f"  Status: {result.status.value}")
        print(f"  Time: {result.execution_time:.2f}s")
        if result.result:
            print(f"  Result: {result.result}")
        if result.error:
            print(f"  Error: {result.error}")

    # Statistics
    stats = executor.get_statistics()
    print(f"\n[Statistics]")
    print(f"Total Executions: {stats['total_executions']}")
    print(f"Cache Hit Rate: {stats['cache_hit_rate']:.1%}")
    print(f"Avg Execution Time: {stats['avg_execution_time']:.2f}s")

    # Cleanup
    executor.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
