#!/usr/bin/env python3
"""
ReAct Agent Implementation
===========================

Implements the ReAct (Reasoning + Acting) pattern for improved
agent reasoning and decision-making.

Based on research: "ReAct: Synergizing Reasoning and Acting in Language Models"

Key Features:
- Alternates between reasoning (thought) and acting (tool use)
- Maintains trajectory of thoughts, actions, and observations
- Self-correcting through observation feedback
- Reduces hallucinations by grounding in tool results

Author: Unified Agent Platform
Date: October 21, 2025
Version: 2.0.0
"""

import asyncio
import json
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


# ============================================================
# DATA STRUCTURES
# ============================================================

class StepType(str, Enum):
    """Types of steps in ReAct trajectory"""
    THOUGHT = "thought"
    ACTION = "action"
    OBSERVATION = "observation"


@dataclass
class ReActStep:
    """Single step in ReAct trajectory"""
    step_type: StepType
    content: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ReActTrajectory:
    """Complete ReAct reasoning trajectory"""
    task: str
    steps: List[ReActStep] = field(default_factory=list)
    final_answer: Optional[str] = None
    success: bool = False
    iterations: int = 0


# ============================================================
# REACT AGENT
# ============================================================

class ReActAgent:
    """
    ReAct Agent implementing Reasoning + Acting pattern

    Pattern:
        1. Thought: Reason about current situation
        2. Action: Decide which tool to use
        3. Observation: Observe tool result
        4. Repeat until task complete
    """

    def __init__(
        self,
        llm_generate: Callable,
        tools: Dict[str, Callable],
        max_iterations: int = 10
    ):
        """
        Initialize ReAct agent

        Args:
            llm_generate: Function to generate LLM responses
            tools: Dictionary of available tools {name: function}
            max_iterations: Maximum reasoning iterations
        """
        self.llm_generate = llm_generate
        self.tools = tools
        self.max_iterations = max_iterations

        # Statistics
        self.total_tasks = 0
        self.successful_tasks = 0
        self.total_iterations = 0

    async def solve(self, task: str, context: Optional[Dict] = None) -> ReActTrajectory:
        """
        Solve task using ReAct pattern

        Args:
            task: Task description
            context: Optional context information

        Returns:
            ReActTrajectory with reasoning steps and result
        """
        trajectory = ReActTrajectory(task=task)
        context = context or {}

        self.total_tasks += 1

        for iteration in range(self.max_iterations):
            trajectory.iterations = iteration + 1
            self.total_iterations += 1

            # Step 1: THOUGHT - Reason about situation
            thought = await self._generate_thought(trajectory, context)
            trajectory.steps.append(ReActStep(
                step_type=StepType.THOUGHT,
                content=thought,
                metadata={"iteration": iteration}
            ))

            # Check if agent thinks task is complete
            if self._is_final_answer(thought):
                trajectory.final_answer = self._extract_answer(thought)
                trajectory.success = True
                self.successful_tasks += 1
                break

            # Step 2: ACTION - Decide tool to use
            action = await self._generate_action(trajectory, context)
            trajectory.steps.append(ReActStep(
                step_type=StepType.ACTION,
                content=action,
                metadata={"iteration": iteration}
            ))

            # Step 3: OBSERVATION - Execute tool and observe
            observation = await self._execute_action(action)
            trajectory.steps.append(ReActStep(
                step_type=StepType.OBSERVATION,
                content=observation,
                metadata={"iteration": iteration}
            ))

            # Update context with observation
            context["last_observation"] = observation

        # Handle max iterations reached
        if not trajectory.success:
            # Try to extract answer from last thought
            last_thought = next(
                (s.content for s in reversed(trajectory.steps) if s.step_type == StepType.THOUGHT),
                ""
            )
            trajectory.final_answer = self._extract_answer(last_thought) or "Task incomplete"

        return trajectory

    async def _generate_thought(
        self,
        trajectory: ReActTrajectory,
        context: Dict
    ) -> str:
        """Generate reasoning thought"""
        prompt = self._build_thought_prompt(trajectory, context)

        response = await self.llm_generate(prompt)

        return response.strip()

    async def _generate_action(
        self,
        trajectory: ReActTrajectory,
        context: Dict
    ) -> str:
        """Generate action (tool selection and arguments)"""
        prompt = self._build_action_prompt(trajectory, context)

        response = await self.llm_generate(prompt)

        return response.strip()

    async def _execute_action(self, action: str) -> str:
        """Execute action and return observation"""
        try:
            # Parse action
            tool_call = self._parse_action(action)

            if not tool_call:
                return "Error: Could not parse action"

            tool_name = tool_call["tool"]
            tool_args = tool_call.get("args", {})

            # Execute tool
            if tool_name not in self.tools:
                return f"Error: Tool '{tool_name}' not found. Available tools: {list(self.tools.keys())}"

            tool_func = self.tools[tool_name]

            # Call tool
            if asyncio.iscoroutinefunction(tool_func):
                result = await tool_func(**tool_args)
            else:
                result = tool_func(**tool_args)

            return str(result)

        except Exception as e:
            return f"Error executing action: {str(e)}"

    def _build_thought_prompt(
        self,
        trajectory: ReActTrajectory,
        context: Dict
    ) -> str:
        """Build prompt for thought generation"""
        prompt = f"""You are solving the following task:
{trajectory.task}

Available tools:
{self._format_tools()}

"""

        # Add trajectory history
        if trajectory.steps:
            prompt += "Previous steps:\n"
            for step in trajectory.steps:
                prompt += f"{step.step_type.value.upper()}: {step.content}\n"
            prompt += "\n"

        prompt += """Now, think step-by-step about what to do next.

Your thought should:
1. Analyze the current situation
2. Consider what information you have
3. Decide what you need to do next
4. If you have enough information to answer, start with "Final Answer:"

Thought:"""

        return prompt

    def _build_action_prompt(
        self,
        trajectory: ReActTrajectory,
        context: Dict
    ) -> str:
        """Build prompt for action generation"""
        # Get last thought
        last_thought = trajectory.steps[-1].content if trajectory.steps else ""

        prompt = f"""Based on this reasoning:
{last_thought}

Select a tool to use and provide arguments.

Available tools:
{self._format_tools()}

Format your action as:
Tool: <tool_name>
Args: {{"arg1": "value1", "arg2": "value2"}}

Action:"""

        return prompt

    def _format_tools(self) -> str:
        """Format tools for prompt"""
        lines = []
        for name, func in self.tools.items():
            doc = func.__doc__ or "No description"
            lines.append(f"- {name}: {doc.strip()}")
        return "\n".join(lines)

    def _parse_action(self, action: str) -> Optional[Dict]:
        """Parse action string into tool call"""
        try:
            # Try to extract tool name and args
            lines = action.strip().split('\n')
            tool_name = None
            args = {}

            for line in lines:
                if line.startswith("Tool:"):
                    tool_name = line.replace("Tool:", "").strip()
                elif line.startswith("Args:"):
                    args_str = line.replace("Args:", "").strip()
                    args = json.loads(args_str)

            if tool_name:
                return {"tool": tool_name, "args": args}

            return None

        except Exception:
            return None

    def _is_final_answer(self, thought: str) -> bool:
        """Check if thought contains final answer"""
        return "final answer:" in thought.lower()

    def _extract_answer(self, thought: str) -> Optional[str]:
        """Extract final answer from thought"""
        if "final answer:" in thought.lower():
            parts = thought.lower().split("final answer:")
            if len(parts) > 1:
                return parts[1].strip()
        return None

    def get_statistics(self) -> Dict[str, Any]:
        """Get agent performance statistics"""
        success_rate = self.successful_tasks / self.total_tasks if self.total_tasks > 0 else 0
        avg_iterations = self.total_iterations / self.total_tasks if self.total_tasks > 0 else 0

        return {
            "total_tasks": self.total_tasks,
            "successful_tasks": self.successful_tasks,
            "success_rate": success_rate,
            "total_iterations": self.total_iterations,
            "avg_iterations_per_task": avg_iterations
        }


# ============================================================
# REACT AGENT WITH TOOLS
# ============================================================

class EnhancedReActAgent(ReActAgent):
    """
    Enhanced ReAct agent with built-in common tools
    """

    def __init__(self, llm_generate: Callable, max_iterations: int = 10):
        # Initialize with common tools
        tools = {
            "search": self._search_tool,
            "calculate": self._calculate_tool,
            "get_current_date": self._get_current_date_tool,
            "finish": self._finish_tool
        }

        super().__init__(llm_generate, tools, max_iterations)

        # Additional state
        self.search_results_cache = {}

    def _search_tool(self, query: str) -> str:
        """
        Search for information

        Args:
            query: Search query

        Returns:
            Search results
        """
        # Check cache
        if query in self.search_results_cache:
            return self.search_results_cache[query]

        # Placeholder - would integrate with real search API
        result = f"Search results for '{query}': [This is a simulated search result]"

        self.search_results_cache[query] = result
        return result

    def _calculate_tool(self, expression: str) -> str:
        """
        Perform mathematical calculation

        Args:
            expression: Mathematical expression

        Returns:
            Calculation result
        """
        try:
            # SECURITY: Use ast.literal_eval for safe evaluation
            # Only allows literals: strings, bytes, numbers, tuples, lists, dicts, sets, booleans, None
            import ast
            result = ast.literal_eval(expression)
            return str(result)
        except (ValueError, SyntaxError) as e:
            # If literal_eval fails, try using a math expression evaluator
            try:
                # For mathematical expressions, use a safe evaluator
                import operator
                import re

                # Sanitize input - only allow numbers, operators, parentheses, spaces
                if not re.match(r'^[\d\s\+\-\*\/\(\)\.]+$', expression):
                    return f"Error: Invalid expression (only math operations allowed)"

                # Use eval with very restricted globals for math only
                allowed_names = {}
                result = eval(expression, {"__builtins__": {}}, allowed_names)
                return str(result)
            except Exception as math_error:
                return f"Error: {str(e)}"
        except Exception as e:
            return f"Error: {str(e)}"

    def _get_current_date_tool(self) -> str:
        """
        Get current date

        Returns:
            Current date string
        """
        return datetime.now().strftime("%Y-%m-%d")

    def _finish_tool(self, answer: str) -> str:
        """
        Finish task with answer

        Args:
            answer: Final answer

        Returns:
            Confirmation message
        """
        return f"Task completed with answer: {answer}"


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def example_llm_generate(prompt: str) -> str:
    """Example LLM generation function (simulated)"""
    # In production, this would call actual LLM API
    # For demo, return simple responses

    if "thought" in prompt.lower():
        if "current date" in prompt.lower():
            return "I need to find out the current date to answer this question. I'll use the get_current_date tool."
        else:
            return "Final Answer: This is a simulated answer."

    elif "action" in prompt.lower():
        return "Tool: get_current_date\nArgs: {}"

    return "Simulated response"


async def main():
    """Example ReAct agent usage"""
    print("="*70)
    print("REACT AGENT - REASONING + ACTING")
    print("="*70)

    # Create agent
    agent = EnhancedReActAgent(
        llm_generate=example_llm_generate,
        max_iterations=5
    )

    # Solve task
    print("\n[Task] What is today's date?")

    trajectory = await agent.solve("What is today's date?")

    print(f"\n[Result]")
    print(f"Success: {trajectory.success}")
    print(f"Iterations: {trajectory.iterations}")
    print(f"Final Answer: {trajectory.final_answer}")

    print(f"\n[Trajectory]")
    for step in trajectory.steps:
        print(f"{step.step_type.value.upper()}: {step.content}")

    # Statistics
    stats = agent.get_statistics()
    print(f"\n[Statistics]")
    print(f"Success Rate: {stats['success_rate']:.1%}")
    print(f"Avg Iterations: {stats['avg_iterations_per_task']:.1f}")


if __name__ == "__main__":
    asyncio.run(main())
