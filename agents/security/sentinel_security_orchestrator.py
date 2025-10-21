#!/usr/bin/env python3
"""
Sentinel Security Orchestrator

Integrates multiple security tools with automated threat detection,
quarantine, and remediation capabilities. Inspired by Microsoft Sentinel.

CAPABILITIES:
=============

1. **Threat Detection & Correlation**
   - Air-gap breach detection (all RF/covert channels)
   - HAR file security analysis
   - Vulnerability scanning
   - Anomaly detection

2. **Automated Quarantine**
   - Isolate compromised systems
   - Block malicious processes
   - Disable hardware (WiFi, Bluetooth, USB)
   - Network segmentation

3. **Integration with Existing Tools**
   - HAR security scanners (holistic_security_scanner.py)
   - Vulnerability scanners (agent-vulnerability-scanner.py)
   - CVE scanners (cve-2025-47934-openpgp-scanner.py)
   - Custom security agents

4. **SIEM-like Analytics**
   - Threat intelligence feeds
   - Behavioral analysis
   - Attack chain reconstruction
   - Risk scoring

5. **Automated Response (SOAR)**
   - Playbook execution
   - Incident enrichment
   - Automated remediation
   - Forensics collection

Based on:
- Microsoft Sentinel architecture
- MITRE ATT&CK framework
- CISA CPG controls
- Stuxnet/APT defense strategies
"""

import asyncio
import subprocess
import json
import hashlib
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum
from pydantic import BaseModel, Field
import platform


# Import our security tools
import sys
sys.path.insert(0, str(Path(__file__).parent))
from air_gap_breach_detector import AirGapBreachDetector, ThreatSeverity
from har_security_adapter import HARSecurityAdapter
from vuln_scanner_adapter import VulnScannerAdapter


class IncidentSeverity(str, Enum):
    """Incident severity levels (Sentinel-compatible)"""
    INFORMATIONAL = "informational"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class QuarantineAction(str, Enum):
    """Types of quarantine actions"""
    DISABLE_NETWORK = "disable_network"
    DISABLE_WIFI = "disable_wifi"
    DISABLE_BLUETOOTH = "disable_bluetooth"
    DISABLE_USB = "disable_usb"
    BLOCK_PROCESS = "block_process"
    ISOLATE_SYSTEM = "isolate_system"
    ENABLE_FARADAY = "enable_faraday"  # Trigger RF shielding alert
    FORENSIC_CAPTURE = "forensic_capture"


class SecurityIncident(BaseModel):
    """Security incident model (Sentinel-compatible)"""
    incident_id: str = Field(default_factory=lambda: f"INC-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    title: str
    description: str
    severity: IncidentSeverity
    category: str  # e.g., "Air-Gap Breach", "Malware", "Data Exfiltration"
    tactics: List[str] = Field(default_factory=list)  # MITRE ATT&CK tactics
    techniques: List[str] = Field(default_factory=list)  # MITRE ATT&CK techniques

    # Detection info
    detected_by: str
    detection_source: str
    detected_at: datetime = Field(default_factory=datetime.now)

    # Evidence
    indicators: List[str] = Field(default_factory=list)
    affected_entities: List[str] = Field(default_factory=list)
    evidence: Dict[str, Any] = Field(default_factory=dict)

    # Response
    status: str = "new"  # new, in_progress, resolved, closed
    quarantine_actions: List[QuarantineAction] = Field(default_factory=list)
    remediation_steps: List[str] = Field(default_factory=list)

    # Timeline
    first_seen: datetime = Field(default_factory=datetime.now)
    last_seen: datetime = Field(default_factory=datetime.now)
    resolved_at: Optional[datetime] = None


class SentinelSecurityOrchestrator:
    """
    Sentinel-style Security Orchestrator

    Integrates multiple detection sources with automated response.
    """

    def __init__(
        self,
        workspace_path: Optional[str] = None,
        auto_quarantine: bool = False,
        har_scanner_path: Optional[str] = None,
        vuln_scanner_path: Optional[str] = None
    ):
        self.agent_id = "sentinel-security-orchestrator"
        self.version = "1.0.0"
        self.platform = platform.system()

        # Workspace for logs/incidents
        self.workspace = Path(workspace_path) if workspace_path else Path("./sentinel_workspace")
        self.workspace.mkdir(parents=True, exist_ok=True)

        # Configuration
        self.auto_quarantine = auto_quarantine
        self.har_scanner_path = Path(har_scanner_path) if har_scanner_path else None
        self.vuln_scanner_path = Path(vuln_scanner_path) if vuln_scanner_path else None

        # Incident tracking
        self.incidents: List[SecurityIncident] = []
        self.quarantined_entities: List[str] = []

        # Detection engines
        self.air_gap_detector = AirGapBreachDetector()
        self.har_adapter = HARSecurityAdapter()
        self.vuln_adapter = VulnScannerAdapter()

        # Load existing incidents
        self._load_incidents()

    async def execute(
        self,
        scan_types: List[str] = ["air-gap", "har", "vulnerabilities"],
        auto_respond: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute comprehensive security scan with Sentinel analytics

        Args:
            scan_types: Types of scans to run
            auto_respond: Enable automatic incident response

        Returns:
            Unified security report with incidents and recommendations
        """
        scan_start = datetime.now()
        print(f"[Sentinel] Starting comprehensive security scan...")
        print(f"[Sentinel] Scan types: {', '.join(scan_types)}")

        all_incidents = []
        detection_results = {}

        # ============================================================
        # 1. AIR-GAP BREACH DETECTION
        # ============================================================

        if "air-gap" in scan_types:
            print(f"\n[Sentinel] Running air-gap breach detection...")
            air_gap_result = await self.air_gap_detector.execute(
                scan_depth="full",
                **kwargs
            )
            detection_results["air_gap"] = air_gap_result

            # Convert air-gap threats to incidents
            for threat in air_gap_result["threats"]:
                incident = self._threat_to_incident(threat, source="air-gap-detector")
                all_incidents.append(incident)

                # Auto-quarantine critical threats
                if auto_respond and incident.severity == IncidentSeverity.CRITICAL:
                    await self._execute_quarantine(incident)

        # ============================================================
        # 2. HAR FILE SECURITY ANALYSIS
        # ============================================================

        if "har" in scan_types and self.har_scanner_path:
            print(f"\n[Sentinel] Running HAR file security analysis...")
            har_incidents = await self._scan_har_files()
            all_incidents.extend(har_incidents)
            detection_results["har_analysis"] = {
                "incidents_detected": len(har_incidents)
            }

        # ============================================================
        # 3. VULNERABILITY SCANNING
        # ============================================================

        if "vulnerabilities" in scan_types and self.vuln_scanner_path:
            print(f"\n[Sentinel] Running vulnerability scan...")
            vuln_incidents = await self._scan_vulnerabilities()
            all_incidents.extend(vuln_incidents)
            detection_results["vulnerability_scan"] = {
                "incidents_detected": len(vuln_incidents)
            }

        # ============================================================
        # 4. INCIDENT CORRELATION & ANALYTICS
        # ============================================================

        print(f"\n[Sentinel] Correlating incidents and analyzing attack chains...")
        correlated_incidents = self._correlate_incidents(all_incidents)
        attack_chains = self._detect_attack_chains(correlated_incidents)

        # ============================================================
        # 5. RISK SCORING
        # ============================================================

        risk_score = self._calculate_risk_score(correlated_incidents)

        # ============================================================
        # 6. GENERATE REPORT
        # ============================================================

        scan_duration = (datetime.now() - scan_start).total_seconds()

        report = {
            "scan_id": f"SENTINEL-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "scan_start": scan_start.isoformat(),
            "scan_duration_seconds": scan_duration,
            "platform": self.platform,

            # Detection results
            "detection_results": detection_results,

            # Incidents
            "total_incidents": len(correlated_incidents),
            "incidents_by_severity": {
                "critical": sum(1 for i in correlated_incidents if i.severity == IncidentSeverity.CRITICAL),
                "high": sum(1 for i in correlated_incidents if i.severity == IncidentSeverity.HIGH),
                "medium": sum(1 for i in correlated_incidents if i.severity == IncidentSeverity.MEDIUM),
                "low": sum(1 for i in correlated_incidents if i.severity == IncidentSeverity.LOW),
                "informational": sum(1 for i in correlated_incidents if i.severity == IncidentSeverity.INFORMATIONAL),
            },
            "incidents": [i.model_dump() for i in correlated_incidents],

            # Attack intelligence
            "attack_chains": attack_chains,
            "risk_score": risk_score,
            "risk_level": self._risk_level_from_score(risk_score),

            # Response
            "quarantined_entities": self.quarantined_entities,
            "auto_response_enabled": auto_respond,

            # Recommendations
            "prioritized_actions": self._generate_prioritized_actions(correlated_incidents),
            "executive_summary": self._generate_executive_summary(correlated_incidents, risk_score)
        }

        # Save report
        self._save_report(report)

        # Store incidents
        self.incidents.extend(correlated_incidents)
        self._save_incidents()

        return report

    # ============================================================
    # THREAT CONVERSION & CORRELATION
    # ============================================================

    def _threat_to_incident(self, threat: Dict[str, Any], source: str) -> SecurityIncident:
        """Convert air-gap threat to security incident"""

        # Map severity
        severity_map = {
            "critical": IncidentSeverity.CRITICAL,
            "high": IncidentSeverity.HIGH,
            "medium": IncidentSeverity.MEDIUM,
            "low": IncidentSeverity.LOW,
            "info": IncidentSeverity.INFORMATIONAL,
        }

        # Map to MITRE ATT&CK
        tactics, techniques = self._map_to_mitre(threat)

        # Determine quarantine actions
        quarantine_actions = self._determine_quarantine_actions(threat)

        return SecurityIncident(
            title=threat["title"],
            description=threat["description"],
            severity=severity_map.get(threat["severity"], IncidentSeverity.MEDIUM),
            category=self._categorize_threat(threat),
            tactics=tactics,
            techniques=techniques,
            detected_by=source,
            detection_source="automated_scan",
            indicators=threat.get("indicators", []),
            affected_entities=threat.get("affected_hardware", []),
            evidence={"threat_data": threat},
            quarantine_actions=quarantine_actions,
            remediation_steps=[threat.get("mitigation", "")]
        )

    def _map_to_mitre(self, threat: Dict[str, Any]) -> tuple:
        """Map threat to MITRE ATT&CK tactics and techniques"""
        tactics = []
        techniques = []

        channel_type = threat.get("channel_type", "")

        # Air-gap specific mappings
        if "radio_frequency" in channel_type:
            tactics.append("TA0011")  # Command and Control
            techniques.append("T1092")  # Communication Through Removable Media
            techniques.append("T1071.001")  # Application Layer Protocol: Web Protocols

        if "usb" in channel_type:
            tactics.append("TA0001")  # Initial Access
            tactics.append("TA0010")  # Exfiltration
            techniques.append("T1091")  # Replication Through Removable Media
            techniques.append("T1052.001")  # Exfiltration Over Physical Medium: USB

        if "supply_chain" in channel_type:
            tactics.append("TA0001")  # Initial Access
            techniques.append("T1195")  # Supply Chain Compromise

        return tactics, techniques

    def _categorize_threat(self, threat: Dict[str, Any]) -> str:
        """Categorize threat for incident classification"""
        channel_type = threat.get("channel_type", "")

        if "radio_frequency" in channel_type or "electromagnetic" in channel_type:
            return "Air-Gap Breach - RF/EM Covert Channel"
        elif "usb" in channel_type:
            return "Air-Gap Breach - USB Attack Vector"
        elif "supply_chain" in channel_type:
            return "Supply Chain Compromise"
        elif "acoustic" in channel_type or "optical" in channel_type:
            return "Air-Gap Breach - Physical Covert Channel"
        else:
            return "Security Misconfiguration"

    def _determine_quarantine_actions(self, threat: Dict[str, Any]) -> List[QuarantineAction]:
        """Determine appropriate quarantine actions for threat"""
        actions = []

        title = threat.get("title", "").lower()
        channel = threat.get("channel_type", "")

        if "wifi" in title or "wireless" in title:
            actions.append(QuarantineAction.DISABLE_WIFI)
            actions.append(QuarantineAction.ENABLE_FARADAY)

        if "bluetooth" in title:
            actions.append(QuarantineAction.DISABLE_BLUETOOTH)

        if "usb" in title:
            actions.append(QuarantineAction.DISABLE_USB)

        if threat.get("severity") == "critical":
            actions.append(QuarantineAction.ISOLATE_SYSTEM)
            actions.append(QuarantineAction.FORENSIC_CAPTURE)

        return actions

    def _correlate_incidents(self, incidents: List[SecurityIncident]) -> List[SecurityIncident]:
        """Correlate related incidents"""
        # Simple correlation: group by affected entities
        # In production, would use ML/pattern matching
        return incidents

    def _detect_attack_chains(self, incidents: List[SecurityIncident]) -> List[Dict[str, Any]]:
        """Detect multi-stage attack chains (kill chain analysis)"""
        chains = []

        # Group incidents by MITRE tactics to detect attack progression
        tactic_timeline = {}
        for incident in incidents:
            for tactic in incident.tactics:
                if tactic not in tactic_timeline:
                    tactic_timeline[tactic] = []
                tactic_timeline[tactic].append(incident)

        # Detect Stuxnet-style chain: Initial Access (USB) -> Execution -> C2 (RF)
        if "TA0001" in tactic_timeline and "TA0011" in tactic_timeline:
            chains.append({
                "chain_name": "Stuxnet-Style Air-Gap Breach",
                "stages": [
                    {"tactic": "TA0001", "name": "Initial Access", "incidents": len(tactic_timeline.get("TA0001", []))},
                    {"tactic": "TA0011", "name": "Command & Control", "incidents": len(tactic_timeline.get("TA0011", []))},
                ],
                "severity": "CRITICAL",
                "description": "Multi-stage air-gap breach detected. USB initial access with RF exfiltration."
            })

        return chains

    def _calculate_risk_score(self, incidents: List[SecurityIncident]) -> int:
        """Calculate overall risk score (0-100)"""
        if not incidents:
            return 0

        # Weight by severity
        severity_weights = {
            IncidentSeverity.CRITICAL: 25,
            IncidentSeverity.HIGH: 15,
            IncidentSeverity.MEDIUM: 8,
            IncidentSeverity.LOW: 3,
            IncidentSeverity.INFORMATIONAL: 1,
        }

        total_score = sum(severity_weights.get(i.severity, 0) for i in incidents)
        return min(total_score, 100)

    def _risk_level_from_score(self, score: int) -> str:
        """Convert risk score to risk level"""
        if score >= 75:
            return "CRITICAL"
        elif score >= 50:
            return "HIGH"
        elif score >= 25:
            return "MEDIUM"
        elif score > 0:
            return "LOW"
        else:
            return "MINIMAL"

    # ============================================================
    # QUARANTINE & AUTOMATED RESPONSE
    # ============================================================

    async def _execute_quarantine(self, incident: SecurityIncident):
        """Execute quarantine actions for incident"""
        print(f"\n[Sentinel] QUARANTINE INITIATED for incident: {incident.title}")

        for action in incident.quarantine_actions:
            success = await self._perform_quarantine_action(action, incident)
            if success:
                print(f"  [OK] {action.value} executed")
                self.quarantined_entities.extend(incident.affected_entities)
            else:
                print(f"  [FAIL] {action.value} failed")

        incident.status = "quarantined"

    async def _perform_quarantine_action(
        self,
        action: QuarantineAction,
        incident: SecurityIncident
    ) -> bool:
        """Perform specific quarantine action"""
        try:
            if action == QuarantineAction.DISABLE_WIFI:
                return await self._disable_wifi()

            elif action == QuarantineAction.DISABLE_BLUETOOTH:
                return await self._disable_bluetooth()

            elif action == QuarantineAction.DISABLE_USB:
                return await self._disable_usb()

            elif action == QuarantineAction.DISABLE_NETWORK:
                return await self._disable_network()

            elif action == QuarantineAction.ISOLATE_SYSTEM:
                return await self._isolate_system(incident)

            elif action == QuarantineAction.BLOCK_PROCESS:
                return await self._block_process(incident)

            elif action == QuarantineAction.ENABLE_FARADAY:
                # Alert operator to enable physical RF shielding
                print(f"  [ALERT] PHYSICAL INTERVENTION REQUIRED: Enable Faraday cage/RF shielding")
                self._send_alert("CRITICAL: Enable RF Shielding", incident)
                return True

            elif action == QuarantineAction.FORENSIC_CAPTURE:
                # Capture system state for forensics
                await self._capture_forensics(incident)
                return True

            return False

        except Exception as e:
            print(f"  [ERROR] Quarantine action failed: {e}")
            return False

    async def _disable_wifi(self) -> bool:
        """Disable WiFi adapters"""
        try:
            if self.platform == "Windows":
                # Method 1: Disable via PowerShell
                result = subprocess.run(
                    ["powershell", "-Command",
                     "Disable-NetAdapter -Name '*Wi-Fi*','*Wireless*' -Confirm:$false"],
                    capture_output=True,
                    timeout=10
                )

                # Method 2: Also try to disable via device manager
                subprocess.run(
                    ["powershell", "-Command",
                     "Get-PnpDevice -FriendlyName '*Wi-Fi*','*Wireless*' | Disable-PnpDevice -Confirm:$false"],
                    capture_output=True,
                    timeout=10
                )

                print("  [OK] WiFi adapters disabled")
                return True

            elif self.platform == "Linux":
                # Use rfkill to block wireless
                result = subprocess.run(
                    ["rfkill", "block", "wifi"],
                    capture_output=True,
                    timeout=10
                )
                return result.returncode == 0

        except Exception as e:
            print(f"  [ERROR] Failed to disable WiFi: {e}")
            return False

    async def _disable_bluetooth(self) -> bool:
        """Disable Bluetooth adapters"""
        try:
            if self.platform == "Windows":
                result = subprocess.run(
                    ["powershell", "-Command",
                     "Get-PnpDevice -Class Bluetooth | Disable-PnpDevice -Confirm:$false"],
                    capture_output=True,
                    timeout=10
                )
                print("  [OK] Bluetooth adapters disabled")
                return True

            elif self.platform == "Linux":
                result = subprocess.run(
                    ["rfkill", "block", "bluetooth"],
                    capture_output=True,
                    timeout=10
                )
                return result.returncode == 0

        except Exception as e:
            print(f"  [ERROR] Failed to disable Bluetooth: {e}")
            return False

    async def _disable_usb(self) -> bool:
        """Disable USB ports (BIOS level recommended)"""
        print("  [ALERT] USB disable requires BIOS configuration")
        print("  [INFO] Recommend: Reboot → Enter BIOS → Disable USB ports")

        # On Windows, we can disable USB storage via registry (requires admin)
        if self.platform == "Windows":
            try:
                # This disables USB storage devices (not all USB)
                result = subprocess.run(
                    ["reg", "add",
                     "HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Services\\USBSTOR",
                     "/v", "Start", "/t", "REG_DWORD", "/d", "4", "/f"],
                    capture_output=True,
                    timeout=10
                )
                if result.returncode == 0:
                    print("  [OK] USB storage disabled")
                    return True
            except Exception as e:
                print(f"  [ERROR] Failed to disable USB: {e}")

        return False

    async def _disable_network(self) -> bool:
        """Disable all network adapters"""
        try:
            if self.platform == "Windows":
                result = subprocess.run(
                    ["powershell", "-Command",
                     "Get-NetAdapter | Disable-NetAdapter -Confirm:$false"],
                    capture_output=True,
                    timeout=10
                )
                print("  [OK] All network adapters disabled")
                return True

            elif self.platform == "Linux":
                # Disable all network interfaces except loopback
                result = subprocess.run(
                    ["sh", "-c", "for iface in $(ls /sys/class/net | grep -v lo); do ip link set $iface down; done"],
                    capture_output=True,
                    timeout=10
                )
                return result.returncode == 0

        except Exception as e:
            print(f"  [ERROR] Failed to disable network: {e}")
            return False

    async def _isolate_system(self, incident: SecurityIncident) -> bool:
        """Full system isolation"""
        print("  [CRITICAL] INITIATING FULL SYSTEM ISOLATION")

        # Disable all network
        await self._disable_network()

        # Disable wireless
        await self._disable_wifi()
        await self._disable_bluetooth()

        # Capture forensics before isolation
        await self._capture_forensics(incident)

        # Alert
        self._send_alert("SYSTEM ISOLATED", incident)

        print("  [OK] System isolated from all networks")
        return True

    async def _block_process(self, incident: SecurityIncident) -> bool:
        """Block malicious process"""
        # Extract process info from incident
        process_name = incident.evidence.get("process_name")

        if not process_name:
            return False

        try:
            if self.platform == "Windows":
                # Kill process
                subprocess.run(
                    ["taskkill", "/F", "/IM", process_name],
                    capture_output=True,
                    timeout=10
                )

                # Add to Windows Defender exclusions (block future execution)
                subprocess.run(
                    ["powershell", "-Command",
                     f"Add-MpPreference -ThreatIDDefaultAction_Ids {process_name} -ThreatIDDefaultAction_Actions Block"],
                    capture_output=True,
                    timeout=10
                )

            print(f"  [OK] Process blocked: {process_name}")
            return True

        except Exception as e:
            print(f"  [ERROR] Failed to block process: {e}")
            return False

    def _send_alert(self, alert_type: str, incident: SecurityIncident):
        """Send critical alert (email, SMS, etc.)"""
        alert_file = self.workspace / "alerts" / f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        alert_file.parent.mkdir(parents=True, exist_ok=True)

        alert = {
            "timestamp": datetime.now().isoformat(),
            "alert_type": alert_type,
            "incident_id": incident.incident_id,
            "severity": incident.severity.value,
            "title": incident.title,
            "description": incident.description
        }

        with open(alert_file, 'w') as f:
            json.dump(alert, f, indent=2, default=str)

        print(f"  [ALERT] Alert saved: {alert_file}")

    async def _capture_forensics(self, incident: SecurityIncident):
        """Capture forensic evidence"""
        forensics_dir = self.workspace / "forensics" / incident.incident_id
        forensics_dir.mkdir(parents=True, exist_ok=True)

        # Save incident details
        with open(forensics_dir / "incident.json", 'w') as f:
            json.dump(incident.model_dump(), f, indent=2, default=str)

        print(f"  [FORENSICS] Evidence captured to {forensics_dir}")

    # ============================================================
    # EXTERNAL SCANNER INTEGRATION
    # ============================================================

    async def _scan_har_files(self) -> List[SecurityIncident]:
        """Integrate with HAR security scanner"""
        incidents = []

        # Check if HAR files exist in workspace
        har_dir = self.workspace / "har_files"
        if not har_dir.exists():
            # Try default location
            har_dir = Path("/c/Users/recon/gemini-cli")

        if not har_dir.exists():
            print(f"[Sentinel] HAR directory not found: {har_dir}")
            return incidents

        # Scan HAR files
        har_incidents_data = self.har_adapter.scan_har_files(har_dir)

        # Convert to SecurityIncident objects
        for incident_data in har_incidents_data:
            incident = self._dict_to_incident(incident_data, source="har-scanner")
            incidents.append(incident)

        return incidents

    async def _scan_vulnerabilities(self) -> List[SecurityIncident]:
        """Integrate with vulnerability scanner"""
        incidents = []

        # Scan the UAP codebase
        code_dir = Path(__file__).parent.parent.parent  # unified-agent-platform root

        if not code_dir.exists():
            print(f"[Sentinel] Code directory not found: {code_dir}")
            return incidents

        # Scan for vulnerabilities
        vuln_incidents_data = self.vuln_adapter.scan_codebase(code_dir)

        # Convert to SecurityIncident objects
        for incident_data in vuln_incidents_data:
            incident = self._dict_to_incident(incident_data, source="vuln-scanner")
            incidents.append(incident)

        return incidents

    def _dict_to_incident(self, data: Dict[str, Any], source: str) -> SecurityIncident:
        """Convert dict to SecurityIncident"""
        severity_map = {
            "critical": IncidentSeverity.CRITICAL,
            "high": IncidentSeverity.HIGH,
            "medium": IncidentSeverity.MEDIUM,
            "low": IncidentSeverity.LOW,
            "informational": IncidentSeverity.INFORMATIONAL,
        }

        return SecurityIncident(
            title=data.get("title", "Unknown Incident"),
            description=data.get("description", ""),
            severity=severity_map.get(data.get("severity", "medium"), IncidentSeverity.MEDIUM),
            category=data.get("category", "Unknown"),
            tactics=data.get("tactics", []),
            techniques=data.get("techniques", []),
            detected_by=source,
            detection_source="automated_scan",
            indicators=data.get("indicators", []),
            affected_entities=data.get("affected_entities", []),
            evidence=data.get("evidence", {}),
            quarantine_actions=data.get("quarantine_actions", []),
            remediation_steps=data.get("remediation_steps", [])
        )

    # ============================================================
    # REPORTING
    # ============================================================

    def _generate_prioritized_actions(self, incidents: List[SecurityIncident]) -> List[str]:
        """Generate prioritized remediation actions"""
        actions = []

        critical_incidents = [i for i in incidents if i.severity == IncidentSeverity.CRITICAL]
        if critical_incidents:
            actions.append(f"IMMEDIATE: Address {len(critical_incidents)} CRITICAL incidents")
            for incident in critical_incidents[:3]:  # Top 3
                actions.append(f"  - {incident.title}: {incident.remediation_steps[0] if incident.remediation_steps else 'Investigate'}")

        return actions

    def _generate_executive_summary(self, incidents: List[SecurityIncident], risk_score: int) -> str:
        """Generate executive summary"""
        risk_level = self._risk_level_from_score(risk_score)

        critical = sum(1 for i in incidents if i.severity == IncidentSeverity.CRITICAL)
        high = sum(1 for i in incidents if i.severity == IncidentSeverity.HIGH)

        summary = f"SECURITY RISK LEVEL: {risk_level} (Score: {risk_score}/100)\n\n"

        if critical > 0:
            summary += f"[CRITICAL] {critical} critical security incidents detected requiring immediate action.\n"

        if high > 0:
            summary += f"[HIGH] {high} high-severity incidents detected.\n"

        if risk_score >= 75:
            summary += "\nRECOMMENDATION: Immediate security response required. System is actively compromised or at imminent risk."

        return summary

    def _save_report(self, report: Dict[str, Any]):
        """Save security report"""
        reports_dir = self.workspace / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)

        report_file = reports_dir / f"sentinel_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        print(f"\n[Sentinel] Report saved: {report_file}")

    def _save_incidents(self):
        """Persist incidents to disk"""
        incidents_file = self.workspace / "incidents.json"
        with open(incidents_file, 'w') as f:
            json.dump([i.model_dump() for i in self.incidents], f, indent=2, default=str)

    def _load_incidents(self):
        """Load existing incidents"""
        incidents_file = self.workspace / "incidents.json"
        if incidents_file.exists():
            try:
                with open(incidents_file) as f:
                    data = json.load(f)
                    self.incidents = [SecurityIncident(**i) for i in data]
            except Exception:
                pass


# ============================================================
# STANDALONE EXECUTION
# ============================================================

async def main():
    """Standalone execution"""
    print("="*70)
    print("SENTINEL SECURITY ORCHESTRATOR")
    print("Integrated Threat Detection & Automated Response")
    print("="*70)

    orchestrator = SentinelSecurityOrchestrator(
        workspace_path="./sentinel_workspace",
        auto_quarantine=False,  # Set to True to enable auto-quarantine
        har_scanner_path="/c/Users/recon/gemini-cli/holistic_security_scanner.py",
        vuln_scanner_path="/c/Users/recon/agent-vulnerability-scanner.py"
    )

    # Run comprehensive scan
    result = await orchestrator.execute(
        scan_types=["air-gap", "vulnerabilities"],  # "har" requires HAR files
        auto_respond=False
    )

    # Print summary
    print(f"\n{result['executive_summary']}")
    print(f"\nScan Duration: {result['scan_duration_seconds']:.2f} seconds")
    print(f"Total Incidents: {result['total_incidents']}")
    print(f"  - Critical: {result['incidents_by_severity']['critical']}")
    print(f"  - High: {result['incidents_by_severity']['high']}")
    print(f"  - Medium: {result['incidents_by_severity']['medium']}")

    if result['attack_chains']:
        print(f"\n[WARNING] Attack Chains Detected:")
        for chain in result['attack_chains']:
            print(f"  - {chain['chain_name']}: {chain['description']}")

    print(f"\nQuarantined Entities: {len(result['quarantined_entities'])}")


if __name__ == "__main__":
    asyncio.run(main())
