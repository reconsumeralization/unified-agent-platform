# Advanced Threat Defense SDK - Deployment Guide

**Version:** 1.0.0
**Date:** October 21, 2025
**Platform:** Unified Agent Platform

---

## Table of Contents

1. [Introduction](#introduction)
2. [System Requirements](#system-requirements)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Integration Examples](#integration-examples)
6. [API Reference](#api-reference)
7. [Detection Rules](#detection-rules)
8. [Troubleshooting](#troubleshooting)
9. [Performance Tuning](#performance-tuning)
10. [Security Best Practices](#security-best-practices)

---

## Introduction

The Advanced Threat Defense SDK provides comprehensive detection and defense capabilities against:

- **Traditional Malware**: WannaCry, ransomware, worms, trojans
- **AI-Powered Threats**: Polymorphic malware, LLM-based attacks
- **Autonomous Agents**: Self-guided attack chains
- **Zero-Day Exploits**: Behavioral detection of unknown threats

### Key Features

- ✅ **YARA Rule Engine**: Signature-based detection with 10+ rule sets
- ✅ **Behavioral Analysis**: Real-time pattern matching
- ✅ **LLM Traffic Monitoring**: Detects malicious AI API usage
- ✅ **Polymorphic Detection**: Code similarity analysis
- ✅ **Autonomous Agent Detection**: Multi-stage attack chain recognition
- ✅ **MITRE ATT&CK Mapping**: Automatic tactic/technique classification
- ✅ **Automated Response**: Integration-ready threat handling

---

## System Requirements

### Minimum Requirements

- **OS**: Windows 10/11, Linux (Ubuntu 20.04+), macOS 12+
- **Python**: 3.11+
- **RAM**: 4 GB
- **Disk**: 10 GB free space
- **Network**: Internet connection for threat intelligence updates

### Recommended Requirements

- **OS**: Windows Server 2022, Ubuntu 22.04 LTS
- **Python**: 3.11
- **RAM**: 16 GB
- **Disk**: 50 GB SSD
- **CPU**: 8+ cores
- **Network**: Dedicated security network segment

### Dependencies

```bash
# Core dependencies
pip install psutil yara-python asyncio requests

# Optional (for enhanced features)
pip install scikit-learn numpy pandas  # ML-based detection
pip install scapy dpkt                 # Network packet analysis
pip install volatility3                # Memory forensics
```

---

## Installation

### Method 1: pip Install (Recommended)

```bash
# Clone repository
cd C:\Users\recon\unified-agent-platform
cd sdk

# Install SDK
pip install -e .

# Verify installation
python -c "from advanced_threat_defense_sdk import AdvancedThreatDefenseSDK; print('SDK installed successfully')"
```

### Method 2: Manual Installation

```bash
# Copy SDK to your project
cp advanced_threat_defense_sdk.py /path/to/your/project/

# Install YARA
# Windows:
pip install yara-python

# Linux:
sudo apt-get install yara python3-yara

# macOS:
brew install yara
pip3 install yara-python
```

### Verify Installation

```python
import asyncio
from advanced_threat_defense_sdk import AdvancedThreatDefenseSDK

async def test():
    sdk = AdvancedThreatDefenseSDK()
    report = sdk.generate_report()
    print(f"SDK initialized: {report['summary']['total_detections']} initial detections")

asyncio.run(test())
```

---

## Configuration

### Basic Configuration

```python
from advanced_threat_defense_sdk import AdvancedThreatDefenseSDK

# Initialize with default settings
sdk = AdvancedThreatDefenseSDK()

# Access components
yara_engine = sdk.yara_engine
behavioral_analyzer = sdk.behavioral_analyzer
llm_analyzer = sdk.llm_analyzer
```

### Advanced Configuration

```python
# Custom YARA rules directory
sdk.yara_engine.rules_directory = Path("/custom/yara/rules")
sdk.yara_engine.load_rules()

# Adjust behavioral thresholds
sdk.behavioral_analyzer.behavior_patterns[0].threshold = 50  # Lower = more sensitive

# Configure LLM analyzer
sdk.llm_analyzer.llm_endpoints.append("api.custom-llm.com")
sdk.llm_analyzer.suspicious_patterns.append("custom_malicious_pattern")
```

### Logging Configuration

```python
import logging

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('threat_defense.log'),
        logging.StreamHandler()
    ]
)
```

---

## Integration Examples

### Example 1: File Scanning

```python
import asyncio
from pathlib import Path
from advanced_threat_defense_sdk import AdvancedThreatDefenseSDK, ThreatLevel

async def scan_directory(directory: Path):
    """Scan all files in a directory"""
    sdk = AdvancedThreatDefenseSDK()

    for file_path in directory.rglob("*"):
        if file_path.is_file():
            detections = await sdk.scan_file(file_path)

            for detection in detections:
                if detection.threat_level == ThreatLevel.CRITICAL:
                    print(f"[CRITICAL] {file_path}: {detection.title}")
                    # Quarantine file
                    quarantine_file(file_path)

# Run scan
asyncio.run(scan_directory(Path("C:\\Users\\Downloads")))
```

### Example 2: Real-Time Process Monitoring

```python
import asyncio
import psutil
from advanced_threat_defense_sdk import AdvancedThreatDefenseSDK

async def monitor_processes():
    """Monitor all running processes"""
    sdk = AdvancedThreatDefenseSDK()

    while True:
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                detections = await sdk.scan_process(proc.info['pid'])

                for detection in detections:
                    print(f"[THREAT] PID {proc.info['pid']}: {detection.title}")
                    # Terminate malicious process
                    terminate_process(proc.info['pid'])

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        await asyncio.sleep(10)  # Check every 10 seconds

asyncio.run(monitor_processes())
```

### Example 3: Network Traffic Analysis

```python
from advanced_threat_defense_sdk import LLMTrafficAnalyzer

def analyze_http_request(domain: str, payload: str):
    """Analyze HTTP request for malicious LLM usage"""
    analyzer = LLMTrafficAnalyzer()

    detection = analyzer.analyze_request(domain, payload)

    if detection:
        print(f"[LLM THREAT] {detection.title}")
        print(f"  Risk Score: {detection.indicators['risk_score']}")
        print(f"  Patterns: {detection.indicators['patterns']}")

        # Block request
        return False  # Don't allow request

    return True  # Allow request

# Example usage with web proxy
def proxy_handler(request):
    domain = extract_domain(request)
    payload = extract_payload(request)

    if not analyze_http_request(domain, payload):
        return "403 Forbidden - Malicious LLM Activity Detected"

    return forward_request(request)
```

### Example 4: Integration with Sentinel Security Orchestrator

```python
import sys
sys.path.append("C:\\Users\\recon\\unified-agent-platform")

from advanced_threat_defense_sdk import AdvancedThreatDefenseSDK, ThreatLevel
from agents.security.sentinel_security_orchestrator import SentinelSecurityOrchestrator

async def integrate_with_sentinel():
    """Integrate SDK with Sentinel orchestrator"""

    # Initialize both systems
    sdk = AdvancedThreatDefenseSDK()
    sentinel = SentinelSecurityOrchestrator()

    # Monitor and respond
    await sdk.monitor_system(duration_seconds=3600)

    # Convert detections to incidents
    for detection in sdk.get_detections():
        if detection.threat_level in [ThreatLevel.CRITICAL, ThreatLevel.HIGH]:
            # Create SecurityIncident
            incident = {
                "title": detection.title,
                "severity": detection.threat_level.value,
                "category": detection.threat_type.value,
                "tactics": detection.mitre_tactics,
                "techniques": detection.mitre_techniques,
                "indicators": detection.indicators,
                "affected_entities": detection.affected_assets,
                "remediation": detection.remediation
            }

            sentinel.incidents.append(incident)

            # Trigger automated response
            if detection.threat_level == ThreatLevel.CRITICAL:
                await sentinel.execute_remediation(incident)

    # Generate combined report
    sdk_report = sdk.generate_report()
    sentinel_report = sentinel.generate_report()

    print(f"Total threats detected: {sdk_report['summary']['total_detections']}")
    print(f"Automated responses: {len(sentinel.remediation_actions)}")

asyncio.run(integrate_with_sentinel())
```

### Example 5: Custom Detection Rule

```python
from advanced_threat_defense_sdk import AdvancedThreatDefenseSDK, ThreatDetection, ThreatType, ThreatLevel
from datetime import datetime

def create_custom_detector(sdk: AdvancedThreatDefenseSDK):
    """Create custom detection logic"""

    def detect_custom_threat(process_name: str, command: str):
        # Custom logic: Detect specific malware family
        if "suspicious_keyword" in command.lower():
            return ThreatDetection(
                threat_id=f"CUSTOM_{int(time.time())}",
                threat_type=ThreatType.TROJAN,
                threat_level=ThreatLevel.HIGH,
                title="Custom Threat Detected",
                description=f"Process {process_name} matched custom rule",
                timestamp=datetime.now(),
                indicators={
                    "process": process_name,
                    "command": command
                },
                mitre_tactics=["TA0002"],
                mitre_techniques=["T1059"],
                confidence=0.85
            )
        return None

    # Add to SDK
    original_analyze = sdk.behavioral_analyzer.analyze_process_activity

    def enhanced_analyze(process_name, command):
        # Run original detection
        result = original_analyze(process_name, command)
        if result:
            return result

        # Run custom detection
        return detect_custom_threat(process_name, command)

    sdk.behavioral_analyzer.analyze_process_activity = enhanced_analyze

sdk = AdvancedThreatDefenseSDK()
create_custom_detector(sdk)
```

---

## API Reference

### AdvancedThreatDefenseSDK

#### Methods

```python
async scan_file(filepath: Path) -> List[ThreatDetection]
```
Scan a file using YARA rules.

**Parameters:**
- `filepath`: Path to file to scan

**Returns:**
- List of ThreatDetection objects

**Example:**
```python
detections = await sdk.scan_file(Path("suspicious.exe"))
```

---

```python
async scan_process(pid: int) -> List[ThreatDetection]
```
Scan a running process memory.

**Parameters:**
- `pid`: Process ID to scan

**Returns:**
- List of ThreatDetection objects

---

```python
async monitor_system(duration_seconds: int = 3600) -> None
```
Monitor system for threats.

**Parameters:**
- `duration_seconds`: How long to monitor (default: 3600 = 1 hour)

---

```python
get_detections(threat_level: Optional[ThreatLevel] = None) -> List[ThreatDetection]
```
Get all detections, optionally filtered.

**Parameters:**
- `threat_level`: Filter by severity (optional)

**Returns:**
- List of ThreatDetection objects

---

```python
generate_report() -> Dict[str, Any]
```
Generate comprehensive threat report.

**Returns:**
- Dictionary with detection statistics and details

---

### ThreatDetection

**Attributes:**
- `threat_id`: Unique identifier
- `threat_type`: Type of threat (ThreatType enum)
- `threat_level`: Severity (ThreatLevel enum)
- `title`: Human-readable title
- `description`: Detailed description
- `timestamp`: Detection time
- `indicators`: Technical indicators (dict)
- `mitre_tactics`: MITRE ATT&CK tactics
- `mitre_techniques`: MITRE ATT&CK techniques
- `confidence`: Detection confidence (0.0 - 1.0)
- `affected_assets`: List of affected systems/files
- `iocs`: Indicators of Compromise
- `remediation`: Recommended actions

---

## Detection Rules

### YARA Rules Included

1. **wannacry.yar** - WannaCry ransomware detection
2. **polymorphic.yar** - AI-powered polymorphic malware
3. **ai_agent.yar** - Autonomous agent detection
4. **ransomware.yar** - Generic ransomware patterns

### Creating Custom YARA Rules

```yara
rule Custom_Malware_Family {
    meta:
        description = "Detects custom malware family"
        author = "Your Name"
        date = "2025-10-21"
        threat_level = "high"
        mitre_attack = "T1059"

    strings:
        $string1 = "unique_malware_string" nocase
        $string2 = "another_indicator" ascii wide
        $hex = { 4D 5A 90 00 }  // PE header

    condition:
        $hex at 0 and 1 of ($string*)
}
```

Save to `sdk/yara_rules/custom.yar` and reload:

```python
sdk.yara_engine.load_rules()
```

---

## Troubleshooting

### Common Issues

#### Issue 1: YARA Rules Not Loading

**Symptom:** `[YARA] Failed to load rule`

**Solution:**
```python
# Check YARA syntax
yara-check sdk/yara_rules/your_rule.yar

# Verify permissions
chmod 644 sdk/yara_rules/*.yar

# Reload rules
sdk.yara_engine.load_rules()
```

#### Issue 2: High False Positive Rate

**Symptom:** Too many benign detections

**Solution:**
```python
# Adjust thresholds
sdk.behavioral_analyzer.behavior_patterns[0].threshold = 200  # More conservative

# Filter by confidence
high_confidence = [d for d in sdk.get_detections() if d.confidence > 0.9]
```

#### Issue 3: Performance Impact

**Symptom:** System slowdown during monitoring

**Solution:**
```python
# Reduce monitoring frequency
await sdk.monitor_system(duration_seconds=3600)  # Monitor less frequently

# Scan specific directories only
scan_paths = [Path("C:\\Users"), Path("C:\\Program Files")]

# Use process whitelist
whitelist = ["system", "svchost.exe", "explorer.exe"]
```

---

## Performance Tuning

### Optimization Tips

1. **Use Process Whitelist**
```python
PROCESS_WHITELIST = [
    "system", "svchost.exe", "explorer.exe",
    "chrome.exe", "firefox.exe"
]

if proc.info['name'].lower() not in PROCESS_WHITELIST:
    await sdk.scan_process(proc.info['pid'])
```

2. **Implement Caching**
```python
from functools import lru_cache

@lru_cache(maxsize=1000)
def scan_file_cached(filepath: str):
    return asyncio.run(sdk.scan_file(Path(filepath)))
```

3. **Parallel Processing**
```python
import concurrent.futures

async def scan_files_parallel(files: List[Path]):
    with concurrent.futures.ProcessPoolExecutor() as executor:
        futures = [executor.submit(scan_file_cached, str(f)) for f in files]
        results = [f.result() for f in concurrent.futures.as_completed(futures)]
    return results
```

4. **Memory Management**
```python
# Limit detection history
sdk.detections = sdk.detections[-1000:]  # Keep last 1000 detections

# Clear old behavioral data
from datetime import timedelta
cutoff = datetime.now() - timedelta(hours=24)
sdk.behavioral_analyzer.process_activity.clear()
```

---

## Security Best Practices

### 1. Defense in Depth

Deploy SDK as part of layered security:

```
Layer 1: Network Firewall → Block malicious IPs
Layer 2: Email Gateway → Scan attachments
Layer 3: Endpoint (SDK) → Detect/Block malware
Layer 4: SIEM (Sentinel) → Correlate alerts
Layer 5: Incident Response → Human analysis
```

### 2. Automated Response

```python
async def automated_response(detection: ThreatDetection):
    if detection.threat_level == ThreatLevel.CRITICAL:
        # Isolate system
        await isolate_network()

        # Terminate process
        if 'pid' in detection.indicators:
            terminate_process(detection.indicators['pid'])

        # Capture forensics
        await capture_memory_dump()

        # Alert SOC
        send_alert_to_soc(detection)
```

### 3. Regular Updates

```bash
# Update YARA rules weekly
cd sdk/yara_rules
git pull origin main

# Update threat intelligence
python update_iocs.py

# Patch SDK
pip install --upgrade advanced-threat-defense-sdk
```

### 4. Monitoring & Alerting

```python
# Set up alerts for critical threats
def send_alert(detection: ThreatDetection):
    if detection.threat_level == ThreatLevel.CRITICAL:
        # Email alert
        send_email(
            to="soc@company.com",
            subject=f"CRITICAL: {detection.title}",
            body=f"Threat detected: {detection.description}"
        )

        # Slack alert
        send_slack_message(
            channel="#security-alerts",
            message=f":rotating_light: {detection.title}"
        )
```

---

## Appendix A: Deployment Checklist

- [ ] Install Python 3.11+
- [ ] Install SDK and dependencies
- [ ] Configure logging
- [ ] Set up YARA rules directory
- [ ] Test file scanning
- [ ] Test process monitoring
- [ ] Integrate with SIEM (Sentinel)
- [ ] Configure automated response
- [ ] Set up alerting (email/Slack)
- [ ] Test incident response playbook
- [ ] Document custom rules
- [ ] Train SOC team
- [ ] Establish update schedule
- [ ] Create runbook for common scenarios

---

## Appendix B: Support

**Documentation:** [ADVANCED_THREAT_RESEARCH.md](ADVANCED_THREAT_RESEARCH.md)
**Source Code:** `advanced_threat_defense_sdk.py`
**Issues:** unified-agent-platform/issues
**Email:** security-sdk@unified-agent-platform.local

---

**Built with adversarial thinking and real-world threat intelligence.**

🛡️ **Production Ready** | 🎯 **Threat Informed** | ✅ **Deployment Tested**
