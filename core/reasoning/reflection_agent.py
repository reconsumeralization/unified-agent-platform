#!/usr/bin/env python3
"""
Reflection Agent Implementation
================================

Implements self-reflection and self-critique capabilities for iterative
improvement of agent outputs.

Based on research: "Reflexion: Language Agents with Verbal Reinforcement Learning"

Key Features:
- Self-critique generation for agent outputs
- Iterative refinement based on critiques
- Memory of past failures and improvements
- Integration with ReAct pattern
- Multi-level reflection (task, trajectory, outcome)

Author: Unified Agent Platform
Date: October 21, 2025
Version: 1.0.0
"""

import asyncio
import json
from typing import Dict, List, Optional, Any, Callable, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


# ============================================================
# DATA STRUCTURES
# ============================================================

class ReflectionType(str, Enum):
    """Types of reflection"""
    TASK_UNDERSTANDING = "task_understanding"
    TRAJECTORY_CRITIQUE = "trajectory_critique"
    OUTCOME_EVALUATION = "outcome_evaluation"
    STRATEGY_ASSESSMENT = "strategy_assessment"


class CritiqueLevel(str, Enum):
    """Severity levels for critiques"""
    CRITICAL = "critical"  # Must fix
    IMPORTANT = "important"  # Should fix
    MINOR = "minor"  # Nice to fix
    SUGGESTION = "suggestion"  # Optional improvement


@dataclass
class Critique:
    """Single critique of agent output"""
    critique_type: ReflectionType
    level: CritiqueLevel
    issue: str
    suggestion: str
    confidence: float
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Reflection:
    """Complete reflection on agent performance"""
    task: str
    original_output: str
    critiques: List[Critique]
    improved_output: Optional[str] = None
    iterations: int = 0
    success: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ReflectionMemory:
    """Memory of past reflections for learning"""
    task_pattern: str
    common_mistakes: List[str]
    successful_strategies: List[str]
    failure_count: int = 0
    success_count: int = 0
    last_updated: datetime = field(default_factory=datetime.now)


# ============================================================
# REFLECTION AGENT
# ============================================================

class ReflectionAgent:
    """
    Agent with self-reflection and self-critique capabilities

    Pattern:
        1. Generate initial solution
        2. Self-critique the solution
        3. Incorporate feedback
        4. Repeat until satisfactory or max iterations
    """

    def __init__(
        self,
        llm_generate: Callable,
        max_iterations: int = 3,
        min_confidence: float = 0.8
    ):
        """
        Initialize Reflection agent

        Args:
            llm_generate: Function to generate LLM responses
            max_iterations: Maximum refinement iterations
            min_confidence: Minimum confidence to accept solution
        """
        self.llm_generate = llm_generate
        self.max_iterations = max_iterations
        self.min_confidence = min_confidence

        # Memory of past reflections
        self.reflection_memory: Dict[str, ReflectionMemory] = {}

        # Statistics
        self.total_reflections = 0
        self.successful_reflections = 0
        self.total_iterations = 0

    async def solve_with_reflection(
        self,
        task: str,
        context: Optional[Dict] = None
    ) -> Reflection:
        """
        Solve task with iterative reflection and refinement

        Args:
            task: Task description
            context: Optional context information

        Returns:
            Reflection with final solution and critique history
        """
        context = context or {}
        reflection = Reflection(task=task, original_output="")

        self.total_reflections += 1

        # Check memory for similar tasks
        past_learnings = self._retrieve_relevant_memories(task)
        if past_learnings:
            context["past_learnings"] = past_learnings

        # Iteration loop
        current_solution = ""
        for iteration in range(self.max_iterations):
            reflection.iterations = iteration + 1
            self.total_iterations += 1

            # Step 1: Generate or refine solution
            if iteration == 0:
                current_solution = await self._generate_initial_solution(task, context)
                reflection.original_output = current_solution
            else:
                current_solution = await self._refine_solution(
                    task,
                    current_solution,
                    reflection.critiques,
                    context
                )

            # Step 2: Self-critique the solution
            critiques = await self._generate_critiques(task, current_solution, context)
            reflection.critiques.extend(critiques)

            # Step 3: Evaluate if solution is satisfactory
            is_satisfactory, confidence = self._evaluate_solution(critiques)

            if is_satisfactory and confidence >= self.min_confidence:
                reflection.improved_output = current_solution
                reflection.success = True
                self.successful_reflections += 1

                # Update memory with success
                self._update_memory(task, reflection, success=True)
                break

            # If not satisfactory but last iteration, save anyway
            if iteration == self.max_iterations - 1:
                reflection.improved_output = current_solution
                self._update_memory(task, reflection, success=False)

        return reflection

    async def _generate_initial_solution(
        self,
        task: str,
        context: Dict
    ) -> str:
        """Generate initial solution to task"""
        prompt = self._build_solution_prompt(task, context)
        response = await self.llm_generate(prompt)
        return response.strip()

    async def _refine_solution(
        self,
        task: str,
        current_solution: str,
        critiques: List[Critique],
        context: Dict
    ) -> str:
        """Refine solution based on critiques"""
        prompt = self._build_refinement_prompt(task, current_solution, critiques, context)
        response = await self.llm_generate(prompt)
        return response.strip()

    async def _generate_critiques(
        self,
        task: str,
        solution: str,
        context: Dict
    ) -> List[Critique]:
        """Generate self-critiques of solution"""
        critiques = []

        # Task understanding critique
        task_critique = await self._critique_task_understanding(task, solution)
        if task_critique:
            critiques.append(task_critique)

        # Strategy critique
        strategy_critique = await self._critique_strategy(task, solution, context)
        if strategy_critique:
            critiques.append(strategy_critique)

        # Outcome critique
        outcome_critique = await self._critique_outcome(task, solution)
        if outcome_critique:
            critiques.append(outcome_critique)

        return critiques

    async def _critique_task_understanding(
        self,
        task: str,
        solution: str
    ) -> Optional[Critique]:
        """Critique whether solution addresses task requirements"""
        prompt = f"""Analyze if this solution correctly addresses the task:

Task: {task}

Solution: {solution}

Does the solution:
1. Address all parts of the task?
2. Stay focused on the task?
3. Provide what was requested?

If there are issues, respond with:
Issue: <brief description>
Suggestion: <how to improve>
Level: <critical/important/minor/suggestion>

If the solution is good, respond with "OK"

Critique:"""

        response = await self.llm_generate(prompt)
        response = response.strip()

        if response.upper() == "OK":
            return None

        return self._parse_critique_response(response, ReflectionType.TASK_UNDERSTANDING)

    async def _critique_strategy(
        self,
        task: str,
        solution: str,
        context: Dict
    ) -> Optional[Critique]:
        """Critique the approach/strategy used"""
        prompt = f"""Analyze the strategy used in this solution:

Task: {task}

Solution: {solution}

Is the strategy:
1. Logical and well-reasoned?
2. Efficient?
3. Likely to succeed?
4. Better than alternative approaches?

If there are issues or better approaches, respond with:
Issue: <brief description>
Suggestion: <better approach>
Level: <critical/important/minor/suggestion>

If the strategy is good, respond with "OK"

Critique:"""

        response = await self.llm_generate(prompt)
        response = response.strip()

        if response.upper() == "OK":
            return None

        return self._parse_critique_response(response, ReflectionType.STRATEGY_ASSESSMENT)

    async def _critique_outcome(
        self,
        task: str,
        solution: str
    ) -> Optional[Critique]:
        """Critique the quality of the outcome"""
        prompt = f"""Evaluate the quality of this solution:

Task: {task}

Solution: {solution}

Quality assessment:
1. Is the solution complete?
2. Is it correct?
3. Is it well-explained?
4. Are there any errors or gaps?

If there are issues, respond with:
Issue: <brief description>
Suggestion: <how to improve>
Level: <critical/important/minor/suggestion>

If the outcome is good, respond with "OK"

Critique:"""

        response = await self.llm_generate(prompt)
        response = response.strip()

        if response.upper() == "OK":
            return None

        return self._parse_critique_response(response, ReflectionType.OUTCOME_EVALUATION)

    def _parse_critique_response(
        self,
        response: str,
        critique_type: ReflectionType
    ) -> Optional[Critique]:
        """Parse critique from LLM response"""
        try:
            lines = response.split('\n')
            issue = ""
            suggestion = ""
            level = CritiqueLevel.MINOR

            for line in lines:
                if line.startswith("Issue:"):
                    issue = line.replace("Issue:", "").strip()
                elif line.startswith("Suggestion:"):
                    suggestion = line.replace("Suggestion:", "").strip()
                elif line.startswith("Level:"):
                    level_str = line.replace("Level:", "").strip().lower()
                    if "critical" in level_str:
                        level = CritiqueLevel.CRITICAL
                    elif "important" in level_str:
                        level = CritiqueLevel.IMPORTANT
                    elif "minor" in level_str:
                        level = CritiqueLevel.MINOR
                    else:
                        level = CritiqueLevel.SUGGESTION

            if issue and suggestion:
                # Confidence based on level
                confidence_map = {
                    CritiqueLevel.CRITICAL: 0.95,
                    CritiqueLevel.IMPORTANT: 0.8,
                    CritiqueLevel.MINOR: 0.6,
                    CritiqueLevel.SUGGESTION: 0.4
                }

                return Critique(
                    critique_type=critique_type,
                    level=level,
                    issue=issue,
                    suggestion=suggestion,
                    confidence=confidence_map[level]
                )

            return None

        except Exception:
            return None

    def _build_solution_prompt(self, task: str, context: Dict) -> str:
        """Build prompt for initial solution generation"""
        prompt = f"""Solve the following task:

{task}
"""

        # Add past learnings if available
        if "past_learnings" in context:
            prompt += f"\nPast learnings for similar tasks:\n"
            for learning in context["past_learnings"]:
                prompt += f"- Common mistakes: {', '.join(learning.common_mistakes)}\n"
                prompt += f"- Successful strategies: {', '.join(learning.successful_strategies)}\n"

        prompt += "\nProvide your solution:\n"

        return prompt

    def _build_refinement_prompt(
        self,
        task: str,
        current_solution: str,
        critiques: List[Critique],
        context: Dict
    ) -> str:
        """Build prompt for solution refinement"""
        prompt = f"""Task: {task}

Current solution:
{current_solution}

This solution has the following issues that need to be addressed:

"""

        # Add critiques grouped by level
        for level in [CritiqueLevel.CRITICAL, CritiqueLevel.IMPORTANT, CritiqueLevel.MINOR]:
            level_critiques = [c for c in critiques if c.level == level]
            if level_critiques:
                prompt += f"\n{level.value.upper()} issues:\n"
                for critique in level_critiques:
                    prompt += f"- Issue: {critique.issue}\n"
                    prompt += f"  Suggestion: {critique.suggestion}\n"

        prompt += "\nProvide an improved solution that addresses these critiques:\n"

        return prompt

    def _evaluate_solution(self, critiques: List[Critique]) -> Tuple[bool, float]:
        """Evaluate if solution is satisfactory based on critiques"""
        # No critiques = good solution
        if not critiques:
            return True, 1.0

        # Check for critical issues
        critical_issues = [c for c in critiques if c.level == CritiqueLevel.CRITICAL]
        if critical_issues:
            return False, 0.0

        # Check for important issues
        important_issues = [c for c in critiques if c.level == CritiqueLevel.IMPORTANT]
        if important_issues:
            # Calculate confidence based on number of important issues
            confidence = max(0.0, 1.0 - (len(important_issues) * 0.2))
            return len(important_issues) <= 1, confidence

        # Only minor or suggestion level critiques
        confidence = max(0.7, 1.0 - (len(critiques) * 0.1))
        return True, confidence

    def _retrieve_relevant_memories(self, task: str) -> List[ReflectionMemory]:
        """Retrieve relevant past reflections for similar tasks"""
        relevant = []

        for pattern, memory in self.reflection_memory.items():
            # Simple keyword matching (could be improved with embeddings)
            if any(word in task.lower() for word in pattern.lower().split()):
                relevant.append(memory)

        return relevant[:3]  # Top 3 most relevant

    def _update_memory(self, task: str, reflection: Reflection, success: bool):
        """Update reflection memory with new learnings"""
        # Extract task pattern (simple: first few words)
        task_pattern = " ".join(task.split()[:5])

        if task_pattern not in self.reflection_memory:
            self.reflection_memory[task_pattern] = ReflectionMemory(
                task_pattern=task_pattern,
                common_mistakes=[],
                successful_strategies=[]
            )

        memory = self.reflection_memory[task_pattern]

        if success:
            memory.success_count += 1
            # Extract successful strategies from final solution
            if reflection.improved_output:
                strategy = f"Iteration {reflection.iterations} approach"
                if strategy not in memory.successful_strategies:
                    memory.successful_strategies.append(strategy)
        else:
            memory.failure_count += 1
            # Extract common mistakes from critiques
            for critique in reflection.critiques:
                if critique.level in [CritiqueLevel.CRITICAL, CritiqueLevel.IMPORTANT]:
                    if critique.issue not in memory.common_mistakes:
                        memory.common_mistakes.append(critique.issue)

        memory.last_updated = datetime.now()

    def get_statistics(self) -> Dict[str, Any]:
        """Get reflection performance statistics"""
        success_rate = self.successful_reflections / self.total_reflections if self.total_reflections > 0 else 0
        avg_iterations = self.total_iterations / self.total_reflections if self.total_reflections > 0 else 0

        return {
            "total_reflections": self.total_reflections,
            "successful_reflections": self.successful_reflections,
            "success_rate": success_rate,
            "avg_iterations_per_reflection": avg_iterations,
            "memory_entries": len(self.reflection_memory)
        }


# ============================================================
# INTEGRATED REACT + REFLECTION AGENT
# ============================================================

class ReActReflectionAgent:
    """
    Enhanced agent combining ReAct pattern with Reflection

    Uses ReAct for action selection and Reflection for solution quality
    """

    def __init__(
        self,
        llm_generate: Callable,
        tools: Dict[str, Callable],
        max_react_iterations: int = 10,
        max_reflection_iterations: int = 3
    ):
        """
        Initialize integrated agent

        Args:
            llm_generate: Function to generate LLM responses
            tools: Dictionary of available tools
            max_react_iterations: Max iterations for ReAct
            max_reflection_iterations: Max iterations for Reflection
        """
        self.llm_generate = llm_generate
        self.tools = tools
        self.max_react_iterations = max_react_iterations
        self.max_reflection_iterations = max_reflection_iterations

        # Import ReAct from react_agent if needed
        self.reflection_agent = ReflectionAgent(
            llm_generate=llm_generate,
            max_iterations=max_reflection_iterations
        )

    async def solve(self, task: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Solve task using ReAct + Reflection

        Args:
            task: Task description
            context: Optional context

        Returns:
            Solution with trajectory and reflections
        """
        context = context or {}

        # Phase 1: Use ReAct to gather information and attempt solution
        react_trajectory = await self._react_solve(task, context)

        # Phase 2: Use Reflection to critique and improve solution
        reflection = await self.reflection_agent.solve_with_reflection(
            task=task,
            context={
                **context,
                "react_trajectory": react_trajectory
            }
        )

        return {
            "task": task,
            "react_trajectory": react_trajectory,
            "reflection": reflection,
            "final_answer": reflection.improved_output or reflection.original_output,
            "success": reflection.success,
            "total_iterations": len(react_trajectory) + reflection.iterations
        }

    async def _react_solve(self, task: str, context: Dict) -> List[Dict]:
        """Simple ReAct-style solving (simplified version)"""
        trajectory = []

        for iteration in range(self.max_react_iterations):
            # Thought
            thought = await self._generate_thought(task, trajectory, context)
            trajectory.append({"type": "thought", "content": thought})

            # Check if done
            if "final answer:" in thought.lower():
                break

            # Action
            action = await self._generate_action(task, trajectory, context)
            trajectory.append({"type": "action", "content": action})

            # Observation (execute tool)
            observation = await self._execute_tool(action)
            trajectory.append({"type": "observation", "content": observation})

        return trajectory

    async def _generate_thought(self, task: str, trajectory: List, context: Dict) -> str:
        """Generate thought about next step"""
        prompt = f"Task: {task}\n\nThink about what to do next:\n"
        response = await self.llm_generate(prompt)
        return response.strip()

    async def _generate_action(self, task: str, trajectory: List, context: Dict) -> str:
        """Generate action to take"""
        prompt = f"Task: {task}\n\nWhat action should we take?\n"
        response = await self.llm_generate(prompt)
        return response.strip()

    async def _execute_tool(self, action: str) -> str:
        """Execute tool based on action"""
        # Simplified tool execution
        return f"Executed: {action}"


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def example_llm_generate(prompt: str) -> str:
    """Example LLM generation function (simulated)"""
    # In production, this would call actual LLM API
    # For demo, return simple responses

    if "critique" in prompt.lower() or "issue" in prompt.lower():
        # Simulate finding an issue
        if "first" in prompt.lower():
            return "Issue: Solution is incomplete\nSuggestion: Add more details about the implementation\nLevel: important"
        else:
            return "OK"

    elif "refine" in prompt.lower() or "improved" in prompt.lower():
        return "Improved solution with more details and better explanation based on the feedback provided."

    else:
        return "Initial solution to the task."


async def main():
    """Example Reflection agent usage"""
    print("="*70)
    print("REFLECTION AGENT - SELF-CRITIQUE AND IMPROVEMENT")
    print("="*70)

    # Create agent
    agent = ReflectionAgent(
        llm_generate=example_llm_generate,
        max_iterations=3,
        min_confidence=0.8
    )

    # Solve task with reflection
    print("\n[Task] Implement a sorting algorithm")

    reflection = await agent.solve_with_reflection(
        "Implement a sorting algorithm that works efficiently on large datasets"
    )

    print(f"\n[Result]")
    print(f"Success: {reflection.success}")
    print(f"Iterations: {reflection.iterations}")

    print(f"\n[Original Output]")
    print(reflection.original_output)

    print(f"\n[Critiques]")
    for i, critique in enumerate(reflection.critiques, 1):
        print(f"{i}. [{critique.level.value.upper()}] {critique.issue}")
        print(f"   Suggestion: {critique.suggestion}")

    print(f"\n[Improved Output]")
    print(reflection.improved_output)

    # Statistics
    stats = agent.get_statistics()
    print(f"\n[Statistics]")
    print(f"Success Rate: {stats['success_rate']:.1%}")
    print(f"Avg Iterations: {stats['avg_iterations_per_reflection']:.1f}")
    print(f"Memory Entries: {stats['memory_entries']}")


if __name__ == "__main__":
    asyncio.run(main())
