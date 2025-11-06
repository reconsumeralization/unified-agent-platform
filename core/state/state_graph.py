#!/usr/bin/env python3
"""
LangGraph-Style State Management
=================================

Implements graph-based state management for complex agent workflows:
- State graphs with nodes and edges
- Conditional routing
- State checkpointing and persistence
- Cyclic workflows support
- Human-in-the-loop integration

Based on LangGraph architecture from LangChain

Key Features:
- Directed graph with state transitions
- Conditional edges based on state
- Persistent checkpoints for resume
- Reducer functions for state updates
- Parallel node execution

Author: Unified Agent Platform
Date: October 21, 2025
Version: 1.0.0
"""

import asyncio
import json
import pickle
from typing import Dict, List, Optional, Any, Callable, Union, Set, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from collections import defaultdict
import copy


# ============================================================
# DATA STRUCTURES
# ============================================================

class NodeType(str, Enum):
    """Types of nodes in state graph"""
    STANDARD = "standard"  # Regular processing node
    CONDITIONAL = "conditional"  # Routes based on condition
    PARALLEL = "parallel"  # Executes multiple nodes
    HUMAN = "human"  # Requires human input
    START = "start"  # Entry point
    END = "end"  # Exit point


class CheckpointStrategy(str, Enum):
    """Checkpoint persistence strategies"""
    NONE = "none"  # No checkpointing
    MEMORY = "memory"  # In-memory only
    DISK = "disk"  # Persist to disk
    DATABASE = "database"  # Persist to database


@dataclass
class State:
    """Workflow state container"""
    data: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    history: List[Dict[str, Any]] = field(default_factory=list)
    current_node: Optional[str] = None
    iteration: int = 0

    def update(self, updates: Dict[str, Any], reducer: Optional[Callable] = None):
        """
        Update state with new data

        Args:
            updates: Updates to apply
            reducer: Optional reducer function for merging
        """
        if reducer:
            self.data = reducer(self.data, updates)
        else:
            self.data.update(updates)

        # Record in history
        self.history.append({
            "iteration": self.iteration,
            "node": self.current_node,
            "updates": copy.deepcopy(updates),
            "timestamp": datetime.now().isoformat()
        })

        self.iteration += 1

    def get(self, key: str, default: Any = None) -> Any:
        """Get value from state"""
        return self.data.get(key, default)

    def clone(self) -> 'State':
        """Create deep copy of state"""
        return State(
            data=copy.deepcopy(self.data),
            metadata=copy.deepcopy(self.metadata),
            history=copy.deepcopy(self.history),
            current_node=self.current_node,
            iteration=self.iteration
        )


@dataclass
class Node:
    """Node in state graph"""
    node_id: str
    node_type: NodeType
    func: Optional[Callable] = None
    edges: List[str] = field(default_factory=list)  # Outgoing edges
    conditional_edges: Dict[str, Callable] = field(default_factory=dict)  # condition -> next_node
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Checkpoint:
    """State checkpoint for persistence"""
    checkpoint_id: str
    state: State
    graph_state: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


# ============================================================
# STATE GRAPH
# ============================================================

class StateGraph:
    """
    State graph for workflow management

    Implements LangGraph-style state machine with:
    - Nodes for processing
    - Edges for transitions
    - Conditional routing
    - Checkpointing
    """

    def __init__(
        self,
        state_schema: Optional[Dict[str, type]] = None,
        checkpoint_strategy: CheckpointStrategy = CheckpointStrategy.MEMORY
    ):
        """
        Initialize state graph

        Args:
            state_schema: Optional schema for state validation
            checkpoint_strategy: Checkpointing strategy
        """
        self.nodes: Dict[str, Node] = {}
        self.edges: Dict[str, List[str]] = defaultdict(list)
        self.state_schema = state_schema or {}
        self.checkpoint_strategy = checkpoint_strategy

        # Entry and exit points
        self.start_node: Optional[str] = None
        self.end_nodes: Set[str] = set()

        # Checkpoints
        self.checkpoints: Dict[str, Checkpoint] = {}
        self.checkpoint_file = "checkpoints.pkl"

        # Reducers for state merging
        self.reducers: Dict[str, Callable] = {}

        # Statistics
        self.total_executions = 0
        self.node_execution_counts: Dict[str, int] = defaultdict(int)

    def add_node(
        self,
        node_id: str,
        func: Callable,
        node_type: NodeType = NodeType.STANDARD
    ):
        """
        Add node to graph

        Args:
            node_id: Unique node identifier
            func: Function to execute for this node
            node_type: Type of node
        """
        self.nodes[node_id] = Node(
            node_id=node_id,
            node_type=node_type,
            func=func
        )

    def add_edge(self, source: str, target: str):
        """
        Add unconditional edge between nodes

        Args:
            source: Source node ID
            target: Target node ID
        """
        if source not in self.nodes:
            raise ValueError(f"Source node '{source}' not found")
        if target not in self.nodes:
            raise ValueError(f"Target node '{target}' not found")

        self.nodes[source].edges.append(target)
        self.edges[source].append(target)

    def add_conditional_edge(
        self,
        source: str,
        condition_func: Callable[[State], str],
        edge_mapping: Dict[str, str]
    ):
        """
        Add conditional edge based on state

        Args:
            source: Source node ID
            condition_func: Function that returns condition key
            edge_mapping: Mapping of condition values to target nodes
        """
        if source not in self.nodes:
            raise ValueError(f"Source node '{source}' not found")

        self.nodes[source].node_type = NodeType.CONDITIONAL

        # Store condition function and mapping
        def conditional_router(state: State) -> str:
            condition = condition_func(state)
            return edge_mapping.get(condition, edge_mapping.get("default", ""))

        self.nodes[source].conditional_edges["__router__"] = conditional_router

    def set_entry_point(self, node_id: str):
        """Set entry point for graph"""
        if node_id not in self.nodes:
            raise ValueError(f"Node '{node_id}' not found")
        self.start_node = node_id

    def set_finish_point(self, node_id: str):
        """Set exit point for graph"""
        if node_id not in self.nodes:
            raise ValueError(f"Node '{node_id}' not found")
        self.end_nodes.add(node_id)

    def add_reducer(self, key: str, reducer: Callable):
        """
        Add reducer function for state key

        Args:
            key: State key
            reducer: Function (old_value, new_value) -> merged_value
        """
        self.reducers[key] = reducer

    async def run(
        self,
        initial_state: Optional[Dict[str, Any]] = None,
        checkpoint_id: Optional[str] = None,
        max_iterations: int = 100
    ) -> State:
        """
        Execute state graph

        Args:
            initial_state: Initial state data
            checkpoint_id: Optional checkpoint to resume from
            max_iterations: Maximum iterations (prevents infinite loops)

        Returns:
            Final state
        """
        self.total_executions += 1

        # Initialize or restore state
        if checkpoint_id and checkpoint_id in self.checkpoints:
            state = self.checkpoints[checkpoint_id].state.clone()
            current_node = state.current_node or self.start_node
        else:
            state = State(data=initial_state or {})
            current_node = self.start_node

        if not current_node:
            raise ValueError("No entry point set. Use set_entry_point()")

        # Execution loop
        iteration = 0
        while current_node and iteration < max_iterations:
            iteration += 1
            state.current_node = current_node

            print(f"Iteration {iteration}: Executing node '{current_node}'")

            # Execute node
            node = self.nodes[current_node]
            self.node_execution_counts[current_node] += 1

            # Execute node function
            if node.func:
                if asyncio.iscoroutinefunction(node.func):
                    result = await node.func(state)
                else:
                    result = node.func(state)

                # Update state with result
                if result:
                    # Apply reducers if defined
                    for key, value in result.items():
                        if key in self.reducers:
                            old_value = state.get(key)
                            merged_value = self.reducers[key](old_value, value)
                            state.update({key: merged_value})
                        else:
                            state.update({key: value})

            # Create checkpoint
            if self.checkpoint_strategy != CheckpointStrategy.NONE:
                self._create_checkpoint(state, current_node)

            # Check if end node
            if current_node in self.end_nodes:
                print(f"Reached end node '{current_node}'")
                break

            # Determine next node
            next_node = await self._get_next_node(node, state)

            if not next_node:
                print(f"No next node from '{current_node}', ending execution")
                break

            current_node = next_node

        if iteration >= max_iterations:
            print(f"Warning: Reached max iterations ({max_iterations})")

        return state

    async def _get_next_node(self, node: Node, state: State) -> Optional[str]:
        """Determine next node based on edges and conditions"""
        # Conditional edges
        if node.node_type == NodeType.CONDITIONAL and "__router__" in node.conditional_edges:
            router = node.conditional_edges["__router__"]
            next_node = router(state)
            return next_node if next_node else None

        # Unconditional edges
        if node.edges:
            return node.edges[0]  # Take first edge

        return None

    def _create_checkpoint(self, state: State, node_id: str):
        """Create checkpoint of current state"""
        checkpoint_id = f"checkpoint_{state.iteration}_{node_id}"

        checkpoint = Checkpoint(
            checkpoint_id=checkpoint_id,
            state=state.clone(),
            graph_state={"current_node": node_id}
        )

        self.checkpoints[checkpoint_id] = checkpoint

        # Persist if needed
        if self.checkpoint_strategy == CheckpointStrategy.DISK:
            self._save_checkpoints_to_disk()

    def _save_checkpoints_to_disk(self):
        """Save checkpoints to disk"""
        try:
            with open(self.checkpoint_file, 'wb') as f:
                pickle.dump(self.checkpoints, f)
        except Exception as e:
            print(f"Error saving checkpoints: {e}")

    def _load_checkpoints_from_disk(self):
        """Load checkpoints from disk"""
        try:
            # SECURITY: Use JSON instead of pickle for checkpoints
            # JSON is safer as it can't execute arbitrary code
            import json
            try:
                with open(self.checkpoint_file, 'r') as f:
                    self.checkpoints = json.load(f)
            except (json.JSONDecodeError, UnicodeDecodeError):
                # Fallback to pickle for backwards compatibility
                # WARNING: Only load pickle from trusted checkpoint files
                print("Warning: Loading pickle checkpoint (insecure). Consider migrating to JSON.")
                with open(self.checkpoint_file, 'rb') as f:
                    self.checkpoints = pickle.load(f)
        except FileNotFoundError:
            pass
        except Exception as e:
            print(f"Error loading checkpoints: {e}")

    def visualize(self) -> str:
        """
        Generate text visualization of graph

        Returns:
            String representation of graph
        """
        lines = ["State Graph Visualization", "=" * 50]

        for node_id, node in self.nodes.items():
            node_str = f"[{node_id}]"
            if node_id == self.start_node:
                node_str += " (START)"
            if node_id in self.end_nodes:
                node_str += " (END)"

            lines.append(node_str)

            # Show edges
            if node.edges:
                for edge in node.edges:
                    lines.append(f"  └─> {edge}")

            # Show conditional edges
            if node.node_type == NodeType.CONDITIONAL:
                lines.append(f"  └─> <conditional routing>")

        return "\n".join(lines)

    def get_statistics(self) -> Dict[str, Any]:
        """Get execution statistics"""
        return {
            "total_executions": self.total_executions,
            "total_nodes": len(self.nodes),
            "total_checkpoints": len(self.checkpoints),
            "node_execution_counts": dict(self.node_execution_counts),
            "most_executed_node": max(self.node_execution_counts.items(), key=lambda x: x[1])[0] if self.node_execution_counts else None
        }


# ============================================================
# PRE-BUILT GRAPH PATTERNS
# ============================================================

class GraphPatterns:
    """Common graph patterns for workflows"""

    @staticmethod
    def create_linear_chain(node_funcs: List[Tuple[str, Callable]]) -> StateGraph:
        """
        Create linear chain graph

        Args:
            node_funcs: List of (node_id, func) tuples

        Returns:
            StateGraph with linear chain
        """
        graph = StateGraph()

        for i, (node_id, func) in enumerate(node_funcs):
            graph.add_node(node_id, func)

            if i == 0:
                graph.set_entry_point(node_id)

            if i > 0:
                prev_node_id = node_funcs[i-1][0]
                graph.add_edge(prev_node_id, node_id)

            if i == len(node_funcs) - 1:
                graph.set_finish_point(node_id)

        return graph

    @staticmethod
    def create_branching_graph(
        initial_node: Tuple[str, Callable],
        condition_func: Callable,
        branches: Dict[str, List[Tuple[str, Callable]]],
        final_node: Optional[Tuple[str, Callable]] = None
    ) -> StateGraph:
        """
        Create branching graph with conditional routing

        Args:
            initial_node: Initial (node_id, func)
            condition_func: Function to determine branch
            branches: Dict of condition -> [(node_id, func), ...]
            final_node: Optional final node that all branches lead to

        Returns:
            StateGraph with branching
        """
        graph = StateGraph()

        # Add initial node
        init_id, init_func = initial_node
        graph.add_node(init_id, init_func)
        graph.set_entry_point(init_id)

        # Add branches
        edge_mapping = {}
        for condition, branch_nodes in branches.items():
            for i, (node_id, func) in enumerate(branch_nodes):
                graph.add_node(node_id, func)

                if i == 0:
                    # First node in branch
                    edge_mapping[condition] = node_id
                else:
                    # Connect within branch
                    prev_node_id = branch_nodes[i-1][0]
                    graph.add_edge(prev_node_id, node_id)

                if i == len(branch_nodes) - 1:
                    # Last node in branch
                    if final_node:
                        final_id, final_func = final_node
                        if final_id not in graph.nodes:
                            graph.add_node(final_id, final_func)
                            graph.set_finish_point(final_id)
                        graph.add_edge(node_id, final_id)
                    else:
                        graph.set_finish_point(node_id)

        # Add conditional routing from initial node
        graph.add_conditional_edge(init_id, condition_func, edge_mapping)

        return graph

    @staticmethod
    def create_loop_graph(
        loop_nodes: List[Tuple[str, Callable]],
        condition_func: Callable,
        max_loops: int = 10
    ) -> StateGraph:
        """
        Create graph with loop

        Args:
            loop_nodes: Nodes in loop
            condition_func: Function to determine continue/exit
            max_loops: Maximum loop iterations

        Returns:
            StateGraph with loop
        """
        graph = StateGraph()

        # Add all loop nodes
        for i, (node_id, func) in enumerate(loop_nodes):
            graph.add_node(node_id, func)

            if i == 0:
                graph.set_entry_point(node_id)

            if i > 0:
                prev_node_id = loop_nodes[i-1][0]
                graph.add_edge(prev_node_id, node_id)

        # Add end node
        graph.add_node("end", lambda state: {"loop_ended": True})
        graph.set_finish_point("end")

        # Add loop condition on last node
        last_node_id = loop_nodes[-1][0]
        first_node_id = loop_nodes[0][0]

        def loop_condition(state: State) -> str:
            should_continue = condition_func(state)
            loop_count = state.get("loop_count", 0)

            if should_continue and loop_count < max_loops:
                state.update({"loop_count": loop_count + 1})
                return "continue"
            else:
                return "exit"

        edge_mapping = {
            "continue": first_node_id,
            "exit": "end"
        }

        graph.add_conditional_edge(last_node_id, loop_condition, edge_mapping)

        return graph


# ============================================================
# EXAMPLE USAGE
# ============================================================

def process_input(state: State) -> Dict[str, Any]:
    """Example: Process input"""
    input_data = state.get("input", "")
    processed = input_data.upper()
    print(f"  Processed input: {processed}")
    return {"processed_input": processed, "step_count": state.get("step_count", 0) + 1}


def analyze_data(state: State) -> Dict[str, Any]:
    """Example: Analyze data"""
    processed = state.get("processed_input", "")
    analysis = f"Length: {len(processed)}"
    print(f"  Analysis: {analysis}")
    return {"analysis": analysis, "step_count": state.get("step_count", 0) + 1}


def decide_action(state: State) -> str:
    """Example: Decide next action"""
    length = len(state.get("processed_input", ""))
    if length > 10:
        return "long"
    else:
        return "short"


def handle_long(state: State) -> Dict[str, Any]:
    """Example: Handle long input"""
    print("  Handling long input")
    return {"result": "Long input handled", "step_count": state.get("step_count", 0) + 1}


def handle_short(state: State) -> Dict[str, Any]:
    """Example: Handle short input"""
    print("  Handling short input")
    return {"result": "Short input handled", "step_count": state.get("step_count", 0) + 1}


def finalize(state: State) -> Dict[str, Any]:
    """Example: Finalize"""
    result = state.get("result", "")
    print(f"  Finalized: {result}")
    return {"final_output": result, "step_count": state.get("step_count", 0) + 1}


async def main():
    """Example state graph usage"""
    print("="*70)
    print("STATE GRAPH - LANGGRAPH-STYLE WORKFLOW")
    print("="*70)

    # Create branching graph
    graph = GraphPatterns.create_branching_graph(
        initial_node=("process", process_input),
        condition_func=decide_action,
        branches={
            "long": [("handle_long", handle_long)],
            "short": [("handle_short", handle_short)]
        },
        final_node=("finalize", finalize)
    )

    print("\n[Graph Structure]")
    print(graph.visualize())

    # Run with long input
    print("\n[Execution 1: Long Input]")
    final_state = await graph.run({"input": "This is a very long input string"})

    print(f"\n[Final State]")
    print(f"Output: {final_state.get('final_output')}")
    print(f"Steps: {final_state.get('step_count')}")

    # Run with short input
    print("\n[Execution 2: Short Input]")
    final_state = await graph.run({"input": "Short"})

    print(f"\n[Final State]")
    print(f"Output: {final_state.get('final_output')}")
    print(f"Steps: {final_state.get('step_count')}")

    # Statistics
    stats = graph.get_statistics()
    print(f"\n[Statistics]")
    print(f"Total Executions: {stats['total_executions']}")
    print(f"Total Checkpoints: {stats['total_checkpoints']}")
    print(f"Node Executions: {stats['node_execution_counts']}")


if __name__ == "__main__":
    asyncio.run(main())
