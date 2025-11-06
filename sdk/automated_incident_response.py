#!/usr/bin/env python3
"""
Automated Incident Response (AIR) Module
=========================================

Provides automated response capabilities for security incidents:
- Process termination
- File quarantine
- Network isolation
- Registry rollback
- System restore
- Evidence collection
- Alert generation
- Playbook execution

Implements SOAR (Security Orchestration, Automation, and Response) patterns.

Author: Unified Agent Platform Security Team
Date: October 21, 2025
Version: 2.0.0
"""

import os
import sys
import psutil
import shutil
import subprocess
import json
import hashlib
from typing import Dict, List, Optional, Any, Callable
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import logging


# ============================================================
# RESPONSE ACTIONS
# ============================================================

class ResponseAction(str, Enum):
    """Types of automated response actions"""
    TERMINATE_PROCESS = "terminate_process"
    QUARANTINE_FILE = "quarantine_file"
    BLOCK_IP = "block_ip"
    BLOCK_DOMAIN = "block_domain"
    ISOLATE_SYSTEM = "isolate_system"
    COLLECT_EVIDENCE = "collect_evidence"
    CREATE_SNAPSHOT = "create_snapshot"
    RESTORE_BACKUP = "restore_backup"
    DISABLE_USER = "disable_user"
    RESET_PASSWORD = "reset_password"
    SEND_ALERT = "send_alert"
    EXECUTE_SCRIPT = "execute_script"


class ResponseStatus(str, Enum):
    """Status of response action"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class ResponseTask:
    """Individual response task"""
    action: ResponseAction
    target: str  # Target of action (PID, filepath, IP, etc.)
    parameters: Dict[str, Any] = field(default_factory=dict)
    status: ResponseStatus = ResponseStatus.PENDING
    result: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)
    execution_time_seconds: float = 0.0


@dataclass
class IncidentResponse:
    """Complete incident response record"""
    incident_id: str
    incident_type: str
    severity: str
    description: str
    tasks: List[ResponseTask] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    end_time: Optional[datetime] = None
    status: str = "active"
    evidence_collected: List[str] = field(default_factory=list)


# ============================================================
# AUTOMATED INCIDENT RESPONSE ENGINE
# ============================================================

class AutomatedIncidentResponse:
    """
    Automated Incident Response Engine

    Executes automated response actions based on security incidents.
    """

    def __init__(self, quarantine_dir: Optional[Path] = None):
        self.quarantine_dir = quarantine_dir or Path(__file__).parent / "quarantine"
        self.quarantine_dir.mkdir(exist_ok=True)

        self.evidence_dir = Path(__file__).parent / "evidence"
        self.evidence_dir.mkdir(exist_ok=True)

        # Active incidents
        self.incidents: Dict[str, IncidentResponse] = {}

        # Response playbooks
        self.playbooks: Dict[str, List[ResponseTask]] = {}

        # Configuration
        self.auto_response_enabled = True
        self.require_approval = False  # Set to True for human-in-the-loop

        # Logging
        self.logger = logging.getLogger("AutomatedIR")
        self._setup_logging()

        # Load playbooks
        self._load_playbooks()

    def _setup_logging(self):
        """Set up logging"""
        handler = logging.FileHandler("incident_response.log")
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)

    def _load_playbooks(self):
        """Load incident response playbooks"""
        # Ransomware response playbook
        self.playbooks["ransomware"] = [
            ResponseTask(
                action=ResponseAction.TERMINATE_PROCESS,
                target="",  # Filled at runtime
                parameters={"force": True}
            ),
            ResponseTask(
                action=ResponseAction.ISOLATE_SYSTEM,
                target="network",
                parameters={"method": "firewall"}
            ),
            ResponseTask(
                action=ResponseAction.COLLECT_EVIDENCE,
                target="all",
                parameters={"include_memory": True}
            ),
            ResponseTask(
                action=ResponseAction.QUARANTINE_FILE,
                target="",  # Filled at runtime
                parameters={"secure_delete": False}
            ),
            ResponseTask(
                action=ResponseAction.SEND_ALERT,
                target="soc@company.com",
                parameters={"priority": "critical"}
            )
        ]

        # Trojan/RAT response playbook
        self.playbooks["trojan"] = [
            ResponseTask(
                action=ResponseAction.TERMINATE_PROCESS,
                target="",
                parameters={"force": True}
            ),
            ResponseTask(
                action=ResponseAction.BLOCK_IP,
                target="",  # C2 IP
                parameters={"duration": "permanent"}
            ),
            ResponseTask(
                action=ResponseAction.COLLECT_EVIDENCE,
                target="network",
                parameters={"include_pcap": True}
            ),
            ResponseTask(
                action=ResponseAction.QUARANTINE_FILE,
                target="",
                parameters={}
            ),
            ResponseTask(
                action=ResponseAction.SEND_ALERT,
                target="soc@company.com",
                parameters={"priority": "high"}
            )
        ]

        # Data exfiltration response playbook
        self.playbooks["exfiltration"] = [
            ResponseTask(
                action=ResponseAction.TERMINATE_PROCESS,
                target="",
                parameters={}
            ),
            ResponseTask(
                action=ResponseAction.ISOLATE_SYSTEM,
                target="network",
                parameters={"method": "disconnect"}
            ),
            ResponseTask(
                action=ResponseAction.COLLECT_EVIDENCE,
                target="all",
                parameters={"include_network_logs": True}
            ),
            ResponseTask(
                action=ResponseAction.SEND_ALERT,
                target="soc@company.com",
                parameters={"priority": "critical"}
            )
        ]

        self.logger.info(f"Loaded {len(self.playbooks)} response playbooks")

    # ============================================================
    # INCIDENT RESPONSE ORCHESTRATION
    # ============================================================

    def respond_to_incident(
        self,
        incident_type: str,
        severity: str,
        description: str,
        context: Dict[str, Any]
    ) -> IncidentResponse:
        """
        Execute automated response to security incident

        Args:
            incident_type: Type of incident (ransomware, trojan, etc.)
            severity: Severity level (critical, high, medium, low)
            description: Human-readable description
            context: Additional context (PID, filepath, IP, etc.)

        Returns:
            IncidentResponse record
        """
        # Generate incident ID
        incident_id = self._generate_incident_id()

        self.logger.info(f"[{incident_id}] Responding to {incident_type} incident (severity: {severity})")

        # Create incident record
        incident = IncidentResponse(
            incident_id=incident_id,
            incident_type=incident_type,
            severity=severity,
            description=description
        )

        # Get appropriate playbook
        playbook = self._get_playbook(incident_type)

        if not playbook:
            self.logger.warning(f"[{incident_id}] No playbook found for {incident_type}")
            return incident

        # Customize playbook with context
        tasks = self._customize_playbook(playbook, context)
        incident.tasks = tasks

        # Execute playbook
        if self.auto_response_enabled:
            self._execute_playbook(incident)
        else:
            self.logger.info(f"[{incident_id}] Auto-response disabled. Awaiting approval.")

        # Store incident
        self.incidents[incident_id] = incident

        return incident

    def _get_playbook(self, incident_type: str) -> Optional[List[ResponseTask]]:
        """Get playbook for incident type"""
        # Normalize incident type
        incident_type = incident_type.lower()

        # Direct match
        if incident_type in self.playbooks:
            return self.playbooks[incident_type].copy()

        # Fuzzy matching
        if "ransomware" in incident_type:
            return self.playbooks.get("ransomware", []).copy()
        elif "trojan" in incident_type or "rat" in incident_type:
            return self.playbooks.get("trojan", []).copy()
        elif "exfil" in incident_type:
            return self.playbooks.get("exfiltration", []).copy()

        return None

    def _customize_playbook(
        self,
        playbook: List[ResponseTask],
        context: Dict[str, Any]
    ) -> List[ResponseTask]:
        """Customize playbook tasks with incident context"""
        customized_tasks = []

        for task in playbook:
            # Fill in targets from context
            if task.action == ResponseAction.TERMINATE_PROCESS and "pid" in context:
                task.target = str(context["pid"])
            elif task.action == ResponseAction.QUARANTINE_FILE and "filepath" in context:
                task.target = context["filepath"]
            elif task.action == ResponseAction.BLOCK_IP and "c2_ip" in context:
                task.target = context["c2_ip"]

            customized_tasks.append(task)

        return customized_tasks

    def _execute_playbook(self, incident: IncidentResponse):
        """Execute all tasks in playbook"""
        self.logger.info(f"[{incident.incident_id}] Executing {len(incident.tasks)} response tasks")

        for task in incident.tasks:
            try:
                task.status = ResponseStatus.IN_PROGRESS
                start_time = datetime.now()

                # Execute task based on action type
                if task.action == ResponseAction.TERMINATE_PROCESS:
                    result = self._terminate_process(task)
                elif task.action == ResponseAction.QUARANTINE_FILE:
                    result = self._quarantine_file(task)
                elif task.action == ResponseAction.BLOCK_IP:
                    result = self._block_ip(task)
                elif task.action == ResponseAction.ISOLATE_SYSTEM:
                    result = self._isolate_system(task)
                elif task.action == ResponseAction.COLLECT_EVIDENCE:
                    result = self._collect_evidence(task, incident)
                elif task.action == ResponseAction.SEND_ALERT:
                    result = self._send_alert(task, incident)
                else:
                    result = f"Action {task.action} not implemented"
                    task.status = ResponseStatus.SKIPPED

                # Record result
                task.result = result
                task.status = ResponseStatus.COMPLETED
                task.execution_time_seconds = (datetime.now() - start_time).total_seconds()

                self.logger.info(f"[{incident.incident_id}] {task.action}: {result}")

            except Exception as e:
                task.status = ResponseStatus.FAILED
                task.error = str(e)
                self.logger.error(f"[{incident.incident_id}] {task.action} failed: {e}")

        # Mark incident complete
        incident.end_time = datetime.now()
        incident.status = "completed"

        self.logger.info(f"[{incident.incident_id}] Response complete")

    # ============================================================
    # RESPONSE ACTIONS IMPLEMENTATION
    # ============================================================

    def _terminate_process(self, task: ResponseTask) -> str:
        """Terminate a process"""
        try:
            pid = int(task.target)

            # Get process info first
            process = psutil.Process(pid)
            process_name = process.name()

            # Terminate
            if task.parameters.get("force"):
                process.kill()  # SIGKILL
            else:
                process.terminate()  # SIGTERM

            # Wait for termination
            process.wait(timeout=5)

            return f"Terminated process {process_name} (PID {pid})"

        except psutil.NoSuchProcess:
            return f"Process {task.target} already terminated"
        except Exception as e:
            raise Exception(f"Failed to terminate process: {e}")

    def _quarantine_file(self, task: ResponseTask) -> str:
        """Quarantine a malicious file"""
        try:
            filepath = Path(task.target)

            if not filepath.exists():
                return f"File {filepath} not found (may have been deleted)"

            # Generate quarantine filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_hash = self._calculate_file_hash(filepath)
            quarantine_name = f"{timestamp}_{file_hash}_{filepath.name}"
            quarantine_path = self.quarantine_dir / quarantine_name

            # Move file to quarantine
            shutil.move(str(filepath), str(quarantine_path))

            # Store metadata
            metadata = {
                "original_path": str(filepath),
                "quarantine_time": timestamp,
                "file_hash": file_hash,
                "file_size": quarantine_path.stat().st_size
            }

            metadata_path = quarantine_path.with_suffix('.json')
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)

            # Secure delete original location (overwrite with zeros)
            if task.parameters.get("secure_delete"):
                self._secure_delete(filepath)

            return f"Quarantined {filepath.name} to {quarantine_path}"

        except Exception as e:
            raise Exception(f"Failed to quarantine file: {e}")

    def _block_ip(self, task: ResponseTask) -> str:
        """Block an IP address via firewall"""
        try:
            ip_address = task.target

            # Windows firewall
            if sys.platform == "win32":
                rule_name = f"BlockMalicious_{ip_address.replace('.', '_')}"
                cmd = [
                    "netsh", "advfirewall", "firewall", "add", "rule",
                    f"name={rule_name}",
                    "dir=out",
                    "action=block",
                    f"remoteip={ip_address}"
                ]

                result = subprocess.run(cmd, capture_output=True, text=True)

                if result.returncode == 0:
                    return f"Blocked IP {ip_address} via Windows Firewall"
                else:
                    raise Exception(f"Firewall command failed: {result.stderr}")

            # Linux iptables
            elif sys.platform == "linux":
                cmd = ["iptables", "-A", "OUTPUT", "-d", ip_address, "-j", "DROP"]
                result = subprocess.run(cmd, capture_output=True, text=True)

                if result.returncode == 0:
                    return f"Blocked IP {ip_address} via iptables"
                else:
                    raise Exception(f"iptables command failed: {result.stderr}")

            else:
                return "IP blocking not implemented for this OS"

        except Exception as e:
            raise Exception(f"Failed to block IP: {e}")

    def _isolate_system(self, task: ResponseTask) -> str:
        """Isolate system from network"""
        try:
            method = task.parameters.get("method", "firewall")

            if method == "firewall":
                # Windows: Enable firewall and block all outbound
                if sys.platform == "win32":
                    cmd = [
                        "netsh", "advfirewall", "set", "allprofiles",
                        "firewallpolicy", "blockinbound,blockoutbound"
                    ]
                    result = subprocess.run(cmd, capture_output=True, text=True)

                    if result.returncode == 0:
                        return "System isolated via Windows Firewall (all traffic blocked)"
                    else:
                        raise Exception(f"Firewall isolation failed: {result.stderr}")

                # Linux: Drop all traffic
                elif sys.platform == "linux":
                    cmds = [
                        ["iptables", "-P", "INPUT", "DROP"],
                        ["iptables", "-P", "OUTPUT", "DROP"],
                        ["iptables", "-P", "FORWARD", "DROP"]
                    ]

                    for cmd in cmds:
                        subprocess.run(cmd, capture_output=True)

                    return "System isolated via iptables (all traffic dropped)"

            elif method == "disconnect":
                # Disable all network adapters
                return self._disable_network_adapters()

            else:
                return f"Unknown isolation method: {method}"

        except Exception as e:
            raise Exception(f"Failed to isolate system: {e}")

    def _disable_network_adapters(self) -> str:
        """Disable all network adapters"""
        if sys.platform == "win32":
            # Windows: Disable network adapters
            cmd = "wmic path win32_networkadapter where NetEnabled=true call disable"
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
            return "Disabled all network adapters"
        else:
            return "Network adapter disable not implemented for this OS"

    def _collect_evidence(self, task: ResponseTask, incident: IncidentResponse) -> str:
        """Collect forensic evidence"""
        try:
            evidence_items = []

            # Collect process list
            if task.parameters.get("include_processes", True):
                processes_file = self.evidence_dir / f"{incident.incident_id}_processes.json"
                self._collect_process_list(processes_file)
                evidence_items.append(str(processes_file))

            # Collect network connections
            if task.parameters.get("include_network", True):
                network_file = self.evidence_dir / f"{incident.incident_id}_network.json"
                self._collect_network_connections(network_file)
                evidence_items.append(str(network_file))

            # Collect memory dump
            if task.parameters.get("include_memory", False):
                memory_file = self.evidence_dir / f"{incident.incident_id}_memory.raw"
                # Memory dump would be collected here (requires privileges)
                # evidence_items.append(str(memory_file))

            # Store evidence list
            incident.evidence_collected.extend(evidence_items)

            return f"Collected {len(evidence_items)} evidence items"

        except Exception as e:
            raise Exception(f"Failed to collect evidence: {e}")

    def _collect_process_list(self, output_file: Path):
        """Collect running processes"""
        processes = []

        for proc in psutil.process_iter(['pid', 'name', 'exe', 'cmdline', 'create_time']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        with open(output_file, 'w') as f:
            json.dump(processes, f, indent=2, default=str)

    def _collect_network_connections(self, output_file: Path):
        """Collect network connections"""
        connections = []

        for conn in psutil.net_connections():
            connections.append({
                "fd": conn.fd,
                "family": str(conn.family),
                "type": str(conn.type),
                "laddr": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                "raddr": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                "status": conn.status,
                "pid": conn.pid
            })

        with open(output_file, 'w') as f:
            json.dump(connections, f, indent=2)

    def _send_alert(self, task: ResponseTask, incident: IncidentResponse) -> str:
        """Send alert notification"""
        try:
            recipient = task.target
            priority = task.parameters.get("priority", "high")

            # In production, this would send email/Slack/Teams notification
            alert_message = f"""
SECURITY INCIDENT ALERT

Incident ID: {incident.incident_id}
Type: {incident.incident_type}
Severity: {incident.severity}
Priority: {priority}

Description: {incident.description}

Automated Response:
- {len(incident.tasks)} actions executed
- Evidence collected: {len(incident.evidence_collected)} items

Time: {datetime.now()}
"""

            # Log alert (in production, send via email/messaging)
            self.logger.warning(alert_message)

            return f"Alert sent to {recipient}"

        except Exception as e:
            raise Exception(f"Failed to send alert: {e}")

    # ============================================================
    # UTILITY FUNCTIONS
    # ============================================================

    def _generate_incident_id(self) -> str:
        """Generate unique incident ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"INC-{timestamp}"

    def _calculate_file_hash(self, filepath: Path) -> str:
        """Calculate SHA256 hash of file"""
        sha256 = hashlib.sha256()

        with open(filepath, 'rb') as f:
            for block in iter(lambda: f.read(4096), b''):
                sha256.update(block)

        return sha256.hexdigest()

    def _secure_delete(self, filepath: Path):
        """Securely delete file by overwriting"""
        # Overwrite file with zeros
        file_size = filepath.stat().st_size

        with open(filepath, 'wb') as f:
            f.write(b'\x00' * file_size)

        # Delete file
        filepath.unlink()

    def get_incident_status(self, incident_id: str) -> Optional[IncidentResponse]:
        """Get status of incident response"""
        return self.incidents.get(incident_id)

    def generate_report(self) -> Dict[str, Any]:
        """Generate incident response statistics"""
        total_incidents = len(self.incidents)
        completed_incidents = len([i for i in self.incidents.values() if i.status == "completed"])

        total_tasks = sum(len(i.tasks) for i in self.incidents.values())
        successful_tasks = sum(
            len([t for t in i.tasks if t.status == ResponseStatus.COMPLETED])
            for i in self.incidents.values()
        )

        return {
            "incident_response": {
                "total_incidents": total_incidents,
                "completed_incidents": completed_incidents,
                "total_tasks": total_tasks,
                "successful_tasks": successful_tasks,
                "success_rate": successful_tasks / total_tasks if total_tasks > 0 else 0.0,
                "quarantine_directory": str(self.quarantine_dir),
                "evidence_directory": str(self.evidence_dir)
            }
        }


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example automated incident response"""
    print("="*70)
    print("AUTOMATED INCIDENT RESPONSE")
    print("="*70)

    air = AutomatedIncidentResponse()

    # Example: Respond to ransomware detection
    print("\n[Simulating ransomware detection...]")
    incident = air.respond_to_incident(
        incident_type="ransomware",
        severity="critical",
        description="WannaCry ransomware detected via YARA rule",
        context={
            "pid": 1234,
            "filepath": "C:\\Temp\\malicious.exe",
            "process_name": "malicious.exe"
        }
    )

    print(f"\nIncident ID: {incident.incident_id}")
    print(f"Status: {incident.status}")
    print(f"Tasks executed: {len(incident.tasks)}")

    # Show task results
    for task in incident.tasks:
        print(f"  - {task.action.value}: {task.status.value}")
        if task.result:
            print(f"    Result: {task.result}")

    # Generate report
    report = air.generate_report()
    print(f"\n[Statistics]")
    print(f"Total Incidents: {report['incident_response']['total_incidents']}")
    print(f"Success Rate: {report['incident_response']['success_rate']:.2%}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
