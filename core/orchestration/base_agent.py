#!/usr/bin/env python3
"""
Base Agent Class - Foundation for all UAP agents

All agents in the Unified Agent Platform inherit from this base class,
which provides:
- Standard interface for agent registration
- Pydantic validation
- Capability declaration
- Status management
- Adversarial defense hooks
"""

from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Any, Set, Callable
from datetime import datetime
from enum import Enum
import uuid
import hashlib
import json
from abc import ABC, abstractmethod

# ============================================================
# ENUMS
# ============================================================

class AgentStatus(str, Enum):
    """Agent execution status"""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETE = "complete"
    ERROR = "error"
    SUSPENDED = "suspended"
    COMPROMISED = "compromised"  # Detected as potentially compromised

class AgentType(str, Enum):
    """Agent category"""
    SECURITY = "security"
    CISA = "cisa"
    INFRASTRUCTURE = "infrastructure"
    PRODUCTIVITY = "productivity"
    ORCHESTRATION = "orchestration"

class AgentCapability(str, Enum):
    """Agent capabilities"""
    # Security capabilities
    VULN_SCANNING = "vulnerability_scanning"
    API_TESTING = "api_testing"
    CODE_ANALYSIS = "code_analysis"
    PENETRATION_TESTING = "penetration_testing"
    THREAT_MODELING = "threat_modeling"

    # CISA capabilities
    EDGE_DEVICE_MONITORING = "edge_device_monitoring"
    CPG_ASSESSMENT = "cpg_assessment"
    INCIDENT_REPORTING = "incident_reporting"
    BASELINE_BEHAVIOR = "baseline_behavior"
    THREAT_INTEL = "threat_intelligence"

    # Infrastructure capabilities
    NETWORK_MONITORING = "network_monitoring"
    LOG_ANALYSIS = "log_analysis"
    SYSTEM_HARDENING = "system_hardening"

    # General capabilities
    REPORTING = "reporting"
    REMEDIATION = "remediation"
    DISCOVERY = "discovery"
    VERIFICATION = "verification"

# ============================================================
# PYDANTIC MODELS
# ============================================================

class AgentMetadata(BaseModel):
    """Agent metadata for registration"""
    agent_id: str = Field(..., description="Unique agent identifier")
    agent_name: str = Field(..., description="Human-readable agent name")
    agent_type: AgentType = Field(..., description="Agent category")
    version: str = Field(default="1.0.0", description="Agent version")
    capabilities: List[AgentCapability] = Field(default_factory=list, description="Agent capabilities")
    description: str = Field(..., description="Agent description")
    author: str = Field(default="UAP", description="Agent author")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")

    # Code signing fields
    code_hash: Optional[str] = Field(None, description="SHA-256 hash of agent code")
    signature: Optional[str] = Field(None, description="Ed25519 signature")

    # Adversarial defense
    sandbox_tested: bool = Field(default=False, description="Passed sandbox testing")
    adversarial_score: int = Field(default=0, ge=0, le=100, description="Adversarial resistance score")

    # Resource requirements
    required_permissions: List[str] = Field(default_factory=list, description="Required system permissions")
    max_memory_mb: int = Field(default=512, description="Maximum memory usage (MB)")
    max_cpu_percent: int = Field(default=50, description="Maximum CPU usage (%)")

class AgentExecutionContext(BaseModel):
    """Context for agent execution"""
    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique execution ID")
    started_at: datetime = Field(default_factory=datetime.now, description="Execution start time")
    completed_at: Optional[datetime] = Field(None, description="Execution completion time")
    status: AgentStatus = Field(default=AgentStatus.IDLE, description="Current status")

    # Input/Output
    inputs: Dict[str, Any] = Field(default_factory=dict, description="Execution inputs")
    outputs: Dict[str, Any] = Field(default_factory=dict, description="Execution outputs")
    errors: List[str] = Field(default_factory=list, description="Execution errors")

    # Metrics
    duration_seconds: Optional[float] = Field(None, description="Execution duration")
    memory_used_mb: Optional[float] = Field(None, description="Memory used")
    cpu_used_percent: Optional[float] = Field(None, description="CPU used")

    # Adversarial monitoring
    anomaly_detected: bool = Field(default=False, description="Anomalous behavior detected")
    anomaly_details: Optional[str] = Field(None, description="Anomaly description")

class AgentHealthCheck(BaseModel):
    """Agent health check result"""
    agent_id: str
    timestamp: datetime = Field(default_factory=datetime.now)
    is_healthy: bool = Field(default=True)
    status: AgentStatus
    last_heartbeat: datetime
    issues: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)

# ============================================================
# BASE AGENT CLASS
# ============================================================

class BaseAgent(ABC):
    """
    Base class for all Unified Agent Platform agents

    All agents must inherit from this class and implement:
    - execute() method
    - validate_inputs() method (optional)
    - cleanup() method (optional)
    """

    def __init__(self):
        """Initialize base agent"""
        # Auto-generate agent ID if not set
        if not hasattr(self, 'agent_id'):
            self.agent_id = f"{self.__class__.__name__.lower()}-{uuid.uuid4().hex[:8]}"

        # Set defaults if not overridden
        if not hasattr(self, 'agent_name'):
            self.agent_name = self.__class__.__name__
        if not hasattr(self, 'agent_type'):
            self.agent_type = AgentType.SECURITY
        if not hasattr(self, 'capabilities'):
            self.capabilities = []
        if not hasattr(self, 'description'):
            self.description = f"{self.__class__.__name__} agent"

        # Initialize metadata
        self.metadata = AgentMetadata(
            agent_id=self.agent_id,
            agent_name=self.agent_name,
            agent_type=self.agent_type,
            capabilities=self.capabilities,
            description=self.description,
            code_hash=self._calculate_code_hash()
        )

        # Initialize state
        self.status = AgentStatus.IDLE
        self.current_execution: Optional[AgentExecutionContext] = None
        self.execution_history: List[AgentExecutionContext] = []

        # Heartbeat for health monitoring
        self.last_heartbeat = datetime.now()

        # Adversarial defense hooks
        self.pre_execution_hooks: List[Callable] = []
        self.post_execution_hooks: List[Callable] = []
        self.anomaly_detectors: List[Callable] = []

        print(f"[Agent Init] {self.agent_id} ({self.agent_type}) initialized")

    # ============================================================
    # ABSTRACT METHODS (must be implemented by subclasses)
    # ============================================================

    @abstractmethod
    async def execute(self, **kwargs) -> Dict[str, Any]:
        """
        Execute agent logic

        Args:
            **kwargs: Agent-specific parameters

        Returns:
            Dict containing execution results
        """
        pass

    # ============================================================
    # OPTIONAL METHODS (can be overridden by subclasses)
    # ============================================================

    async def validate_inputs(self, **kwargs) -> bool:
        """
        Validate execution inputs (override in subclass for custom validation)

        Args:
            **kwargs: Inputs to validate

        Returns:
            True if inputs are valid, False otherwise
        """
        return True

    async def cleanup(self):
        """
        Cleanup after execution (override in subclass for custom cleanup)
        """
        pass

    # ============================================================
    # EXECUTION LIFECYCLE
    # ============================================================

    async def run(self, **kwargs) -> Dict[str, Any]:
        """
        Full execution lifecycle with validation and adversarial checks

        Args:
            **kwargs: Execution parameters

        Returns:
            Execution results
        """
        # Create execution context
        self.current_execution = AgentExecutionContext(
            inputs=kwargs,
            status=AgentStatus.RUNNING
        )
        self.status = AgentStatus.RUNNING

        try:
            # Pre-execution hooks (adversarial checks)
            for hook in self.pre_execution_hooks:
                await hook(self, kwargs)

            # Validate inputs
            if not await self.validate_inputs(**kwargs):
                raise ValueError("Input validation failed")

            # Update heartbeat
            self.heartbeat()

            # Execute agent logic
            result = await self.execute(**kwargs)

            # Post-execution hooks (anomaly detection)
            for hook in self.post_execution_hooks:
                await hook(self, result)

            # Check for anomalies
            anomaly_detected = await self._check_anomalies(result)
            if anomaly_detected:
                self.current_execution.anomaly_detected = True
                self.current_execution.anomaly_details = "Anomalous behavior detected in execution"
                self.status = AgentStatus.COMPROMISED
            else:
                self.status = AgentStatus.COMPLETE

            # Update execution context
            self.current_execution.outputs = result
            self.current_execution.status = self.status
            self.current_execution.completed_at = datetime.now()
            self.current_execution.duration_seconds = (
                self.current_execution.completed_at - self.current_execution.started_at
            ).total_seconds()

        except Exception as e:
            # Handle errors
            self.status = AgentStatus.ERROR
            self.current_execution.status = AgentStatus.ERROR
            self.current_execution.errors.append(str(e))
            self.current_execution.completed_at = datetime.now()
            raise

        finally:
            # Cleanup
            await self.cleanup()

            # Save to history
            self.execution_history.append(self.current_execution)

            # Limit history size
            if len(self.execution_history) > 100:
                self.execution_history = self.execution_history[-100:]

            # Reset current execution
            temp_execution = self.current_execution
            self.current_execution = None

            return temp_execution.outputs if temp_execution else {}

    # ============================================================
    # HEALTH & MONITORING
    # ============================================================

    def heartbeat(self):
        """Update heartbeat timestamp"""
        self.last_heartbeat = datetime.now()

    def get_health(self) -> AgentHealthCheck:
        """Get agent health status"""
        # Check if heartbeat is recent (within last 60 seconds)
        heartbeat_age = (datetime.now() - self.last_heartbeat).total_seconds()
        is_healthy = heartbeat_age < 60 and self.status != AgentStatus.COMPROMISED

        issues = []
        if heartbeat_age >= 60:
            issues.append(f"No heartbeat for {heartbeat_age:.0f} seconds")
        if self.status == AgentStatus.ERROR:
            issues.append("Agent in error state")
        if self.status == AgentStatus.COMPROMISED:
            issues.append("Agent potentially compromised")

        return AgentHealthCheck(
            agent_id=self.agent_id,
            is_healthy=is_healthy,
            status=self.status,
            last_heartbeat=self.last_heartbeat,
            issues=issues,
            metrics={
                "total_executions": len(self.execution_history),
                "successful_executions": sum(1 for e in self.execution_history if e.status == AgentStatus.COMPLETE),
                "failed_executions": sum(1 for e in self.execution_history if e.status == AgentStatus.ERROR),
            }
        )

    # ============================================================
    # ADVERSARIAL DEFENSE
    # ============================================================

    def register_pre_execution_hook(self, hook: Callable):
        """Register pre-execution hook for adversarial checks"""
        self.pre_execution_hooks.append(hook)

    def register_post_execution_hook(self, hook: Callable):
        """Register post-execution hook for anomaly detection"""
        self.post_execution_hooks.append(hook)

    def register_anomaly_detector(self, detector: Callable):
        """Register anomaly detection function"""
        self.anomaly_detectors.append(detector)

    async def _check_anomalies(self, result: Dict[str, Any]) -> bool:
        """
        Check for anomalous behavior

        Args:
            result: Execution result to analyze

        Returns:
            True if anomaly detected, False otherwise
        """
        for detector in self.anomaly_detectors:
            if await detector(self, result):
                return True
        return False

    # ============================================================
    # CODE SIGNING
    # ============================================================

    def _calculate_code_hash(self) -> str:
        """Calculate SHA-256 hash of agent code"""
        # Get agent class source code
        import inspect
        source = inspect.getsource(self.__class__)

        # Calculate hash
        return hashlib.sha256(source.encode()).hexdigest()

    def sign_code(self, private_key) -> str:
        """
        Sign agent code with ed25519 private key

        Args:
            private_key: Ed25519 private key

        Returns:
            Hex-encoded signature
        """
        import nacl.signing

        # Sign code hash
        signed = private_key.sign(self.metadata.code_hash.encode())
        self.metadata.signature = signed.signature.hex()

        return self.metadata.signature

    def verify_signature(self, public_key) -> bool:
        """
        Verify agent code signature

        Args:
            public_key: Ed25519 public key

        Returns:
            True if signature is valid, False otherwise
        """
        import nacl.signing
        import nacl.exceptions

        if not self.metadata.signature:
            return False

        try:
            public_key.verify(
                self.metadata.code_hash.encode(),
                bytes.fromhex(self.metadata.signature)
            )
            return True
        except nacl.exceptions.BadSignatureError:
            return False

    # ============================================================
    # SERIALIZATION
    # ============================================================

    def to_dict(self) -> Dict[str, Any]:
        """Convert agent to dictionary"""
        return {
            "metadata": self.metadata.dict(),
            "status": self.status.value,
            "last_heartbeat": self.last_heartbeat.isoformat(),
            "execution_count": len(self.execution_history),
            "current_execution": self.current_execution.dict() if self.current_execution else None,
        }

    def to_json(self) -> str:
        """Convert agent to JSON"""
        return json.dumps(self.to_dict(), indent=2)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id={self.agent_id} status={self.status.value}>"
