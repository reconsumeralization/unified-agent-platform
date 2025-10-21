"""
Unified Agent Platform - Core Orchestration

This module provides the core orchestration system that integrates:
- Existing Pydantic agent orchestrator
- New CISA-aligned agents
- Agent registry and discovery
- Message bus communication
- Knowledge base management
"""

from .base_agent import BaseAgent, AgentCapability, AgentStatus
from .background_agent_manager import (
    BackgroundAgentManager,
    AgentTask,
    AgentTaskStatus,
    TaskPriority,
    TaskMetrics
)

# TODO: Implement these modules
# from .orchestrator import UnifiedOrchestrator
# from .registry import AgentRegistry
# from .message_bus import MessageBus, Message, MessagePriority
# from .knowledge_base import KnowledgeBase, KnowledgeItem

__all__ = [
    "BaseAgent",
    "AgentCapability",
    "AgentStatus",
    "BackgroundAgentManager",
    "AgentTask",
    "AgentTaskStatus",
    "TaskPriority",
    "TaskMetrics",
    # "UnifiedOrchestrator",
    # "AgentRegistry",
    # "MessageBus",
    # "Message",
    # "MessagePriority",
    # "KnowledgeBase",
    # "KnowledgeItem",
]
