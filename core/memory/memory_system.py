#!/usr/bin/env python3
"""
Comprehensive Memory System
============================

Implements multi-tier memory architecture for agents:
- Vector Memory: Semantic similarity search
- Episodic Memory: Temporal event sequences
- Semantic Memory: Knowledge graph and facts
- Working Memory: Short-term context
- Long-term Memory: Persistent storage

Based on research: Hybrid memory systems with RAG integration

Key Features:
- FAISS vector database for similarity search
- Temporal episodic memory with decay
- Knowledge graph for semantic relationships
- Memory consolidation and forgetting
- Multi-modal memory (text, code, data)

Author: Unified Agent Platform
Date: October 21, 2025
Version: 1.0.0
"""

import asyncio
import json
import numpy as np
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from collections import defaultdict
import hashlib
import pickle


# ============================================================
# DATA STRUCTURES
# ============================================================

class MemoryType(str, Enum):
    """Types of memory"""
    VECTOR = "vector"  # Semantic similarity
    EPISODIC = "episodic"  # Temporal events
    SEMANTIC = "semantic"  # Knowledge/facts
    WORKING = "working"  # Short-term
    PROCEDURAL = "procedural"  # Skills/procedures


class MemoryImportance(str, Enum):
    """Importance levels for memories"""
    CRITICAL = "critical"  # Never forget
    HIGH = "high"  # Important
    MEDIUM = "medium"  # Normal
    LOW = "low"  # Can forget


@dataclass
class Memory:
    """Single memory unit"""
    memory_id: str
    memory_type: MemoryType
    content: Any
    embedding: Optional[np.ndarray] = None
    importance: MemoryImportance = MemoryImportance.MEDIUM
    timestamp: datetime = field(default_factory=datetime.now)
    access_count: int = 0
    last_accessed: datetime = field(default_factory=datetime.now)
    decay_rate: float = 0.1  # How quickly memory fades
    metadata: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        """Generate memory ID if not provided"""
        if not self.memory_id:
            content_str = str(self.content)
            self.memory_id = hashlib.sha256(
                (content_str + str(self.timestamp)).encode()
            ).hexdigest()[:16]

    def access(self):
        """Record memory access"""
        self.access_count += 1
        self.last_accessed = datetime.now()

    def get_strength(self) -> float:
        """
        Calculate memory strength based on recency and access

        Returns:
            Float between 0 and 1
        """
        # Time decay
        time_diff = (datetime.now() - self.last_accessed).total_seconds()
        time_factor = np.exp(-self.decay_rate * time_diff / 3600)  # Decay per hour

        # Access frequency boost
        access_factor = min(1.0, np.log1p(self.access_count) / 5)

        # Importance boost
        importance_map = {
            MemoryImportance.CRITICAL: 1.0,
            MemoryImportance.HIGH: 0.8,
            MemoryImportance.MEDIUM: 0.5,
            MemoryImportance.LOW: 0.3
        }
        importance_factor = importance_map[self.importance]

        # Combined strength
        strength = (time_factor * 0.4 + access_factor * 0.3 + importance_factor * 0.3)

        return min(1.0, strength)


@dataclass
class Episode:
    """Episodic memory - sequence of related events"""
    episode_id: str
    events: List[Memory]
    context: Dict[str, Any]
    start_time: datetime
    end_time: Optional[datetime] = None
    summary: Optional[str] = None


@dataclass
class SemanticNode:
    """Node in knowledge graph"""
    node_id: str
    content: str
    node_type: str  # entity, concept, fact, etc.
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SemanticEdge:
    """Edge in knowledge graph"""
    source_id: str
    target_id: str
    relation: str
    confidence: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


# ============================================================
# VECTOR MEMORY (FAISS-based)
# ============================================================

class VectorMemory:
    """
    Vector-based memory using FAISS for similarity search

    Stores embeddings and retrieves by semantic similarity
    """

    def __init__(self, embedding_dim: int = 384, max_memories: int = 10000):
        """
        Initialize vector memory

        Args:
            embedding_dim: Dimension of embeddings
            max_memories: Maximum memories to store
        """
        self.embedding_dim = embedding_dim
        self.max_memories = max_memories

        # Try to use FAISS if available, otherwise use numpy
        self.use_faiss = False
        try:
            import faiss
            self.index = faiss.IndexFlatL2(embedding_dim)
            self.use_faiss = True
        except ImportError:
            # Fallback to numpy-based search
            self.embeddings = []
            self.use_faiss = False

        self.memories: List[Memory] = []
        self.id_to_index: Dict[str, int] = {}

    def add(self, memory: Memory):
        """Add memory to vector store"""
        if memory.embedding is None:
            # Generate placeholder embedding (in practice, use sentence transformers)
            memory.embedding = self._generate_embedding(memory.content)

        if self.use_faiss:
            self.index.add(np.array([memory.embedding], dtype=np.float32))
        else:
            self.embeddings.append(memory.embedding)

        idx = len(self.memories)
        self.memories.append(memory)
        self.id_to_index[memory.memory_id] = idx

        # Prune if exceeded max
        if len(self.memories) > self.max_memories:
            self._prune_memories()

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        min_strength: float = 0.1
    ) -> List[Tuple[Memory, float]]:
        """
        Search for similar memories

        Args:
            query_embedding: Query vector
            top_k: Number of results
            min_strength: Minimum memory strength

        Returns:
            List of (Memory, similarity_score) tuples
        """
        if not self.memories:
            return []

        if self.use_faiss:
            # FAISS search
            distances, indices = self.index.search(
                np.array([query_embedding], dtype=np.float32),
                min(top_k * 2, len(self.memories))  # Get extra for filtering
            )
            results = []
            for idx, dist in zip(indices[0], distances[0]):
                if idx < len(self.memories):
                    memory = self.memories[idx]
                    if memory.get_strength() >= min_strength:
                        similarity = 1.0 / (1.0 + dist)  # Convert distance to similarity
                        memory.access()
                        results.append((memory, similarity))
            results.sort(key=lambda x: x[1], reverse=True)
            return results[:top_k]
        else:
            # Numpy-based search
            similarities = []
            for i, emb in enumerate(self.embeddings):
                dist = np.linalg.norm(query_embedding - emb)
                similarity = 1.0 / (1.0 + dist)
                memory = self.memories[i]
                if memory.get_strength() >= min_strength:
                    memory.access()
                    similarities.append((memory, similarity))

            similarities.sort(key=lambda x: x[1], reverse=True)
            return similarities[:top_k]

    def _generate_embedding(self, content: Any) -> np.ndarray:
        """
        Generate embedding for content

        In production, use sentence-transformers or OpenAI embeddings
        For now, use simple hash-based embedding
        """
        content_str = str(content)
        # Simple hash-based embedding (replace with real embeddings)
        hash_val = int(hashlib.sha256(content_str.encode()).hexdigest(), 16)
        np.random.seed(hash_val % (2**32))
        embedding = np.random.randn(self.embedding_dim).astype(np.float32)
        embedding = embedding / np.linalg.norm(embedding)  # Normalize
        return embedding

    def _prune_memories(self):
        """Remove weakest memories to stay under max"""
        # Sort by strength
        memories_with_strength = [(m, m.get_strength()) for m in self.memories]
        memories_with_strength.sort(key=lambda x: x[1], reverse=True)

        # Keep top memories
        self.memories = [m for m, _ in memories_with_strength[:self.max_memories]]

        # Rebuild index
        self.id_to_index = {m.memory_id: i for i, m in enumerate(self.memories)}

        if self.use_faiss:
            import faiss
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            embeddings = np.array([m.embedding for m in self.memories], dtype=np.float32)
            self.index.add(embeddings)
        else:
            self.embeddings = [m.embedding for m in self.memories]

    def get_statistics(self) -> Dict[str, Any]:
        """Get memory statistics"""
        if not self.memories:
            return {
                "total_memories": 0,
                "avg_strength": 0.0,
                "avg_access_count": 0.0
            }

        strengths = [m.get_strength() for m in self.memories]
        access_counts = [m.access_count for m in self.memories]

        return {
            "total_memories": len(self.memories),
            "avg_strength": np.mean(strengths),
            "avg_access_count": np.mean(access_counts),
            "min_strength": np.min(strengths),
            "max_strength": np.max(strengths)
        }


# ============================================================
# EPISODIC MEMORY
# ============================================================

class EpisodicMemory:
    """
    Episodic memory for temporal event sequences

    Stores events in temporal order with context
    """

    def __init__(self, max_episodes: int = 1000):
        """
        Initialize episodic memory

        Args:
            max_episodes: Maximum episodes to store
        """
        self.max_episodes = max_episodes
        self.episodes: List[Episode] = []
        self.current_episode: Optional[Episode] = None
        self.episode_index: Dict[str, Episode] = {}

    def start_episode(self, context: Dict[str, Any]) -> str:
        """
        Start new episode

        Args:
            context: Episode context

        Returns:
            Episode ID
        """
        episode_id = f"ep_{datetime.now().timestamp()}"
        self.current_episode = Episode(
            episode_id=episode_id,
            events=[],
            context=context,
            start_time=datetime.now()
        )
        return episode_id

    def add_event(self, memory: Memory):
        """Add event to current episode"""
        if self.current_episode is None:
            self.start_episode({})

        self.current_episode.events.append(memory)

    def end_episode(self, summary: Optional[str] = None):
        """End current episode"""
        if self.current_episode is None:
            return

        self.current_episode.end_time = datetime.now()
        self.current_episode.summary = summary

        self.episodes.append(self.current_episode)
        self.episode_index[self.current_episode.episode_id] = self.current_episode

        # Prune if needed
        if len(self.episodes) > self.max_episodes:
            removed = self.episodes.pop(0)
            del self.episode_index[removed.episode_id]

        self.current_episode = None

    def retrieve_recent_episodes(
        self,
        n: int = 5,
        time_window: Optional[timedelta] = None
    ) -> List[Episode]:
        """
        Retrieve recent episodes

        Args:
            n: Number of episodes
            time_window: Time window to search

        Returns:
            List of episodes
        """
        if time_window:
            cutoff = datetime.now() - time_window
            relevant = [e for e in self.episodes if e.start_time >= cutoff]
        else:
            relevant = self.episodes

        return relevant[-n:]

    def retrieve_by_context(self, context_key: str, context_value: Any) -> List[Episode]:
        """Retrieve episodes matching context"""
        return [
            e for e in self.episodes
            if e.context.get(context_key) == context_value
        ]

    def get_statistics(self) -> Dict[str, Any]:
        """Get episodic memory statistics"""
        if not self.episodes:
            return {
                "total_episodes": 0,
                "avg_events_per_episode": 0.0,
                "total_events": 0
            }

        total_events = sum(len(e.events) for e in self.episodes)

        return {
            "total_episodes": len(self.episodes),
            "avg_events_per_episode": total_events / len(self.episodes),
            "total_events": total_events,
            "current_episode_active": self.current_episode is not None
        }


# ============================================================
# SEMANTIC MEMORY (Knowledge Graph)
# ============================================================

class SemanticMemory:
    """
    Semantic memory using knowledge graph

    Stores facts, concepts, and relationships
    """

    def __init__(self):
        """Initialize semantic memory"""
        self.nodes: Dict[str, SemanticNode] = {}
        self.edges: List[SemanticEdge] = []
        self.adjacency: Dict[str, List[SemanticEdge]] = defaultdict(list)

    def add_node(self, node: SemanticNode):
        """Add node to knowledge graph"""
        self.nodes[node.node_id] = node

    def add_edge(self, edge: SemanticEdge):
        """Add edge to knowledge graph"""
        if edge.source_id not in self.nodes or edge.target_id not in self.nodes:
            return  # Both nodes must exist

        self.edges.append(edge)
        self.adjacency[edge.source_id].append(edge)

    def add_fact(self, subject: str, relation: str, object: str, confidence: float = 1.0):
        """
        Add fact to knowledge graph

        Args:
            subject: Subject entity
            relation: Relation type
            object: Object entity
            confidence: Confidence in fact
        """
        # Create nodes if they don't exist
        subject_id = f"node_{hashlib.sha256(subject.encode()).hexdigest()[:8]}"
        object_id = f"node_{hashlib.sha256(object.encode()).hexdigest()[:8]}"

        if subject_id not in self.nodes:
            self.add_node(SemanticNode(
                node_id=subject_id,
                content=subject,
                node_type="entity"
            ))

        if object_id not in self.nodes:
            self.add_node(SemanticNode(
                node_id=object_id,
                content=object,
                node_type="entity"
            ))

        # Create edge
        self.add_edge(SemanticEdge(
            source_id=subject_id,
            target_id=object_id,
            relation=relation,
            confidence=confidence
        ))

    def query(self, subject: str, relation: Optional[str] = None) -> List[Tuple[str, str, float]]:
        """
        Query knowledge graph

        Args:
            subject: Subject to query
            relation: Optional relation filter

        Returns:
            List of (relation, object, confidence) tuples
        """
        # Find subject node
        subject_id = None
        for node_id, node in self.nodes.items():
            if node.content == subject:
                subject_id = node_id
                break

        if not subject_id:
            return []

        # Find edges
        results = []
        for edge in self.adjacency[subject_id]:
            if relation is None or edge.relation == relation:
                target_node = self.nodes[edge.target_id]
                results.append((edge.relation, target_node.content, edge.confidence))

        return results

    def traverse(self, start_node_content: str, max_hops: int = 2) -> Set[str]:
        """
        Traverse graph from starting node

        Args:
            start_node_content: Starting node content
            max_hops: Maximum hops to traverse

        Returns:
            Set of reachable node contents
        """
        # Find start node
        start_id = None
        for node_id, node in self.nodes.items():
            if node.content == start_node_content:
                start_id = node_id
                break

        if not start_id:
            return set()

        # BFS traversal
        visited = set()
        queue = [(start_id, 0)]
        reachable = set()

        while queue:
            node_id, hops = queue.pop(0)

            if node_id in visited or hops > max_hops:
                continue

            visited.add(node_id)
            reachable.add(self.nodes[node_id].content)

            # Add neighbors
            for edge in self.adjacency[node_id]:
                if edge.target_id not in visited:
                    queue.append((edge.target_id, hops + 1))

        return reachable

    def get_statistics(self) -> Dict[str, Any]:
        """Get semantic memory statistics"""
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "avg_edges_per_node": len(self.edges) / len(self.nodes) if self.nodes else 0
        }


# ============================================================
# UNIFIED MEMORY SYSTEM
# ============================================================

class UnifiedMemorySystem:
    """
    Comprehensive memory system combining all memory types

    Provides unified interface for all memory operations
    """

    def __init__(
        self,
        embedding_dim: int = 384,
        max_vector_memories: int = 10000,
        max_episodes: int = 1000,
        enable_consolidation: bool = True
    ):
        """
        Initialize unified memory system

        Args:
            embedding_dim: Embedding dimension for vector memory
            max_vector_memories: Max vector memories
            max_episodes: Max episodes
            enable_consolidation: Enable memory consolidation
        """
        self.vector_memory = VectorMemory(embedding_dim, max_vector_memories)
        self.episodic_memory = EpisodicMemory(max_episodes)
        self.semantic_memory = SemanticMemory()

        self.working_memory: List[Memory] = []
        self.max_working_memory = 20

        self.enable_consolidation = enable_consolidation
        self.consolidation_threshold = 100  # Consolidate every N memories

        self.total_memories_added = 0

    async def add_memory(
        self,
        content: Any,
        memory_type: MemoryType = MemoryType.VECTOR,
        importance: MemoryImportance = MemoryImportance.MEDIUM,
        metadata: Optional[Dict] = None
    ) -> Memory:
        """
        Add memory to appropriate store(s)

        Args:
            content: Memory content
            memory_type: Type of memory
            importance: Importance level
            metadata: Optional metadata

        Returns:
            Created Memory object
        """
        memory = Memory(
            memory_id="",
            memory_type=memory_type,
            content=content,
            importance=importance,
            metadata=metadata or {}
        )

        # Add to appropriate stores
        if memory_type in [MemoryType.VECTOR, MemoryType.WORKING]:
            self.vector_memory.add(memory)

        if memory_type == MemoryType.EPISODIC:
            self.episodic_memory.add_event(memory)

        if memory_type == MemoryType.WORKING:
            self.working_memory.append(memory)
            if len(self.working_memory) > self.max_working_memory:
                # Move oldest to vector memory
                old = self.working_memory.pop(0)
                if old not in [m for m, _ in self.vector_memory.search(old.embedding or np.zeros(384), top_k=1)]:
                    self.vector_memory.add(old)

        self.total_memories_added += 1

        # Periodic consolidation
        if self.enable_consolidation and self.total_memories_added % self.consolidation_threshold == 0:
            await self._consolidate_memories()

        return memory

    async def retrieve(
        self,
        query: str,
        memory_types: Optional[List[MemoryType]] = None,
        top_k: int = 5,
        time_window: Optional[timedelta] = None
    ) -> List[Memory]:
        """
        Retrieve relevant memories

        Args:
            query: Query string
            memory_types: Types of memory to search
            top_k: Number of results
            time_window: Time window for episodic search

        Returns:
            List of relevant memories
        """
        memory_types = memory_types or [MemoryType.VECTOR, MemoryType.EPISODIC]
        all_memories = []

        # Search vector memory
        if MemoryType.VECTOR in memory_types or MemoryType.WORKING in memory_types:
            query_embedding = self.vector_memory._generate_embedding(query)
            vector_results = self.vector_memory.search(query_embedding, top_k=top_k)
            all_memories.extend([m for m, _ in vector_results])

        # Search working memory
        if MemoryType.WORKING in memory_types:
            all_memories.extend(self.working_memory[-top_k:])

        # Search episodic memory
        if MemoryType.EPISODIC in memory_types:
            recent_episodes = self.episodic_memory.retrieve_recent_episodes(
                n=top_k,
                time_window=time_window
            )
            for episode in recent_episodes:
                all_memories.extend(episode.events)

        # Remove duplicates and sort by strength
        unique_memories = {m.memory_id: m for m in all_memories}.values()
        sorted_memories = sorted(unique_memories, key=lambda m: m.get_strength(), reverse=True)

        return sorted_memories[:top_k]

    async def _consolidate_memories(self):
        """Consolidate memories from working to long-term"""
        # Move important working memories to vector memory
        for memory in self.working_memory:
            if memory.importance in [MemoryImportance.HIGH, MemoryImportance.CRITICAL]:
                self.vector_memory.add(memory)

    def get_comprehensive_statistics(self) -> Dict[str, Any]:
        """Get statistics from all memory systems"""
        return {
            "vector_memory": self.vector_memory.get_statistics(),
            "episodic_memory": self.episodic_memory.get_statistics(),
            "semantic_memory": self.semantic_memory.get_statistics(),
            "working_memory_size": len(self.working_memory),
            "total_memories_added": self.total_memories_added
        }


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example memory system usage"""
    print("="*70)
    print("UNIFIED MEMORY SYSTEM - MULTI-TIER MEMORY")
    print("="*70)

    # Create memory system
    memory_system = UnifiedMemorySystem(
        embedding_dim=384,
        max_vector_memories=10000,
        enable_consolidation=True
    )

    # Add various memories
    print("\n[Adding Memories]")

    await memory_system.add_memory(
        "Python is a high-level programming language",
        memory_type=MemoryType.SEMANTIC,
        importance=MemoryImportance.HIGH
    )

    await memory_system.add_memory(
        "User asked about implementing sorting algorithms",
        memory_type=MemoryType.EPISODIC,
        importance=MemoryImportance.MEDIUM
    )

    await memory_system.add_memory(
        "Quick sort has O(n log n) average time complexity",
        memory_type=MemoryType.VECTOR,
        importance=MemoryImportance.HIGH
    )

    # Retrieve memories
    print("\n[Retrieving Memories]")
    results = await memory_system.retrieve(
        "sorting algorithms",
        top_k=3
    )

    for i, memory in enumerate(results, 1):
        print(f"{i}. [{memory.memory_type.value}] {memory.content}")
        print(f"   Strength: {memory.get_strength():.2f}")

    # Add semantic knowledge
    print("\n[Building Knowledge Graph]")
    memory_system.semantic_memory.add_fact("Python", "is_a", "programming language")
    memory_system.semantic_memory.add_fact("Python", "supports", "object-oriented programming")
    memory_system.semantic_memory.add_fact("Python", "created_by", "Guido van Rossum")

    query_results = memory_system.semantic_memory.query("Python")
    print(f"Facts about Python:")
    for relation, obj, confidence in query_results:
        print(f"  - {relation}: {obj} (confidence: {confidence:.2f})")

    # Statistics
    stats = memory_system.get_comprehensive_statistics()
    print(f"\n[Statistics]")
    print(f"Vector Memory: {stats['vector_memory']['total_memories']} memories")
    print(f"Episodic Memory: {stats['episodic_memory']['total_episodes']} episodes")
    print(f"Semantic Memory: {stats['semantic_memory']['total_nodes']} nodes")
    print(f"Working Memory: {stats['working_memory_size']} items")


if __name__ == "__main__":
    asyncio.run(main())
