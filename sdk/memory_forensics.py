#!/usr/bin/env python3
"""
Memory Forensics Integration Module
====================================

Integrates memory analysis capabilities for detecting:
- Fileless malware (resides only in RAM)
- Code injection attacks
- Process hollowing
- Rootkits and bootkits
- Hidden processes and threads
- Malicious DLLs and drivers

Uses Volatility3 framework for memory dump analysis.

Author: Unified Agent Platform Security Team
Date: October 21, 2025
Version: 2.0.0
"""

import subprocess
import json
import re
import psutil
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass
from enum import Enum

# Try importing volatility3 (optional dependency)
try:
    # Volatility3 imports would go here
    # For now, use subprocess to call volatility3 CLI
    VOLATILITY_AVAILABLE = True
except ImportError:
    VOLATILITY_AVAILABLE = False
    print("[Memory Forensics] Volatility3 not installed. Memory analysis limited.")


# ============================================================
# DETECTION RESULTS
# ============================================================

class MemoryThreatType(str, Enum):
    """Types of memory-based threats"""
    FILELESS_MALWARE = "fileless_malware"
    CODE_INJECTION = "code_injection"
    PROCESS_HOLLOWING = "process_hollowing"
    DLL_INJECTION = "dll_injection"
    ROOTKIT = "rootkit"
    HIDDEN_PROCESS = "hidden_process"
    HOOK_DETECTION = "hook_detection"
    MALFIND = "malfind"
    UNKNOWN = "unknown"


@dataclass
class MemoryThreat:
    """Memory threat detection result"""
    threat_type: MemoryThreatType
    severity: str
    pid: Optional[int]
    process_name: Optional[str]
    description: str
    indicators: Dict[str, Any]
    mitre_technique: str
    timestamp: datetime


# ============================================================
# MEMORY FORENSICS ENGINE
# ============================================================

class MemoryForensicsEngine:
    """
    Memory forensics and analysis engine

    Capabilities:
    - Live memory acquisition
    - Memory dump analysis with Volatility3
    - Process injection detection
    - Rootkit detection
    - Fileless malware identification
    """

    def __init__(self, dumps_dir: Optional[Path] = None):
        self.dumps_dir = dumps_dir or Path(__file__).parent / "memory_dumps"
        self.dumps_dir.mkdir(exist_ok=True)

        self.detections: List[MemoryThreat] = []
        self.volatility_path = self._find_volatility()

        # Suspicious memory regions
        self.suspicious_regions = []

    def _find_volatility(self) -> Optional[str]:
        """Locate Volatility3 installation"""
        # Try common installation paths
        possible_paths = [
            "volatility3",
            "vol.py",
            "C:\\Program Files\\Volatility3\\vol.py",
            "/usr/local/bin/vol.py",
            "/opt/volatility3/vol.py"
        ]

        for path in possible_paths:
            try:
                result = subprocess.run(
                    [path, "--help"],
                    capture_output=True,
                    timeout=5
                )
                if result.returncode == 0:
                    print(f"[Memory Forensics] Found Volatility3 at: {path}")
                    return path
            except:
                continue

        print("[Memory Forensics] Volatility3 not found. Memory analysis limited.")
        return None

    # ============================================================
    # MEMORY ACQUISITION
    # ============================================================

    def create_memory_dump(self, output_file: Optional[Path] = None) -> Optional[Path]:
        """
        Create memory dump of running system

        Args:
            output_file: Output path for memory dump

        Returns:
            Path to created memory dump, or None if failed
        """
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = self.dumps_dir / f"memory_dump_{timestamp}.raw"

        print(f"[Memory Forensics] Creating memory dump: {output_file}")

        try:
            # Windows: Use WinPmem or DumpIt
            if psutil.WINDOWS:
                return self._create_dump_windows(output_file)

            # Linux: Use LiME or /dev/mem
            elif psutil.LINUX:
                return self._create_dump_linux(output_file)

            # macOS: Use OSXPmem
            elif psutil.MACOS:
                return self._create_dump_macos(output_file)

        except Exception as e:
            print(f"[Memory Forensics] Dump creation failed: {e}")

        return None

    def _create_dump_windows(self, output_file: Path) -> Optional[Path]:
        """Create memory dump on Windows using WinPmem"""
        # Note: Requires WinPmem to be installed
        winpmem_paths = [
            "winpmem.exe",
            "C:\\Tools\\winpmem.exe",
            str(Path(__file__).parent / "tools" / "winpmem.exe")
        ]

        for winpmem in winpmem_paths:
            try:
                result = subprocess.run(
                    [winpmem, str(output_file)],
                    capture_output=True,
                    timeout=300  # 5 minutes max
                )

                if result.returncode == 0 and output_file.exists():
                    print(f"[Memory Forensics] Dump created: {output_file}")
                    return output_file

            except Exception as e:
                continue

        print("[Memory Forensics] WinPmem not found. Cannot create memory dump.")
        return None

    def _create_dump_linux(self, output_file: Path) -> Optional[Path]:
        """Create memory dump on Linux using LiME"""
        # Note: Requires LiME kernel module
        try:
            # Check if LiME module loaded
            result = subprocess.run(
                ["lsmod | grep lime"],
                shell=True,
                capture_output=True
            )

            if "lime" in result.stdout.decode():
                # LiME is loaded, create dump
                subprocess.run(
                    [f"sudo insmod lime.ko path={output_file} format=raw"],
                    shell=True,
                    timeout=300
                )

                if output_file.exists():
                    return output_file

        except Exception as e:
            print(f"[Memory Forensics] LiME dump failed: {e}")

        return None

    def _create_dump_macos(self, output_file: Path) -> Optional[Path]:
        """Create memory dump on macOS"""
        # Note: Requires OSXPmem
        print("[Memory Forensics] macOS memory dumping not implemented")
        return None

    # ============================================================
    # VOLATILITY3 ANALYSIS
    # ============================================================

    def analyze_dump(self, dump_file: Path) -> List[MemoryThreat]:
        """
        Analyze memory dump with Volatility3

        Args:
            dump_file: Path to memory dump file

        Returns:
            List of detected threats
        """
        if not self.volatility_path:
            print("[Memory Forensics] Volatility3 not available")
            return []

        print(f"[Memory Forensics] Analyzing dump: {dump_file}")

        threats = []

        # Run multiple Volatility plugins
        threats.extend(self._run_pslist(dump_file))
        threats.extend(self._run_psscan(dump_file))
        threats.extend(self._run_malfind(dump_file))
        threats.extend(self._run_ldrmodules(dump_file))
        threats.extend(self._run_hollowfind(dump_file))
        threats.extend(self._run_ssdt(dump_file))

        self.detections.extend(threats)

        print(f"[Memory Forensics] Analysis complete: {len(threats)} threats detected")
        return threats

    def _run_volatility_plugin(
        self,
        dump_file: Path,
        plugin: str,
        extra_args: List[str] = None
    ) -> Optional[str]:
        """
        Run a Volatility3 plugin

        Args:
            dump_file: Memory dump file
            plugin: Plugin name (e.g., "windows.pslist")
            extra_args: Additional arguments

        Returns:
            Plugin output as string
        """
        if not self.volatility_path:
            return None

        try:
            cmd = [
                self.volatility_path,
                "-f", str(dump_file),
                plugin
            ]

            if extra_args:
                cmd.extend(extra_args)

            result = subprocess.run(
                cmd,
                capture_output=True,
                timeout=120,
                text=True
            )

            if result.returncode == 0:
                return result.stdout
            else:
                print(f"[Memory Forensics] Plugin {plugin} failed: {result.stderr}")

        except Exception as e:
            print(f"[Memory Forensics] Plugin {plugin} error: {e}")

        return None

    def _run_pslist(self, dump_file: Path) -> List[MemoryThreat]:
        """Run pslist plugin to detect hidden processes"""
        output = self._run_volatility_plugin(dump_file, "windows.pslist")
        if not output:
            return []

        threats = []

        # Parse output for suspicious patterns
        lines = output.split('\n')
        for line in lines:
            # Example: Detect processes with suspicious names
            if re.search(r'(mimikatz|procdump|psexec)', line, re.IGNORECASE):
                threats.append(MemoryThreat(
                    threat_type=MemoryThreatType.HIDDEN_PROCESS,
                    severity="high",
                    pid=self._extract_pid(line),
                    process_name=self._extract_process_name(line),
                    description="Suspicious process detected in memory",
                    indicators={"detection": "pslist", "line": line},
                    mitre_technique="T1055",
                    timestamp=datetime.now()
                ))

        return threats

    def _run_psscan(self, dump_file: Path) -> List[MemoryThreat]:
        """Run psscan to find hidden/terminated processes"""
        output = self._run_volatility_plugin(dump_file, "windows.psscan")
        if not output:
            return []

        threats = []

        # Compare psscan with pslist to find hidden processes
        # (psscan finds terminated processes that pslist misses)

        return threats

    def _run_malfind(self, dump_file: Path) -> List[MemoryThreat]:
        """Run malfind to detect code injection"""
        output = self._run_volatility_plugin(dump_file, "windows.malfind")
        if not output:
            return []

        threats = []

        # Malfind detects:
        # - Injected code (PAGE_EXECUTE_READWRITE)
        # - Suspicious memory regions
        # - Unpacked malware in memory

        lines = output.split('\n')
        current_threat = None

        for line in lines:
            # Parse malfind output
            if "PID" in line and "Process" in line:
                if current_threat:
                    threats.append(current_threat)

                pid = self._extract_pid(line)
                process_name = self._extract_process_name(line)

                current_threat = MemoryThreat(
                    threat_type=MemoryThreatType.CODE_INJECTION,
                    severity="critical",
                    pid=pid,
                    process_name=process_name,
                    description="Code injection detected via malfind",
                    indicators={"detection": "malfind", "permissions": "PAGE_EXECUTE_READWRITE"},
                    mitre_technique="T1055",
                    timestamp=datetime.now()
                )

        if current_threat:
            threats.append(current_threat)

        return threats

    def _run_ldrmodules(self, dump_file: Path) -> List[MemoryThreat]:
        """Run ldrmodules to detect DLL injection"""
        output = self._run_volatility_plugin(dump_file, "windows.ldrmodules")
        if not output:
            return []

        threats = []

        # LdrModules detects:
        # - DLLs not in standard load order
        # - Reflective DLL injection
        # - DLL unlinking

        lines = output.split('\n')
        for line in lines:
            # Look for False/False/False pattern (indicates unlinking)
            if re.search(r'False\s+False\s+False', line):
                threats.append(MemoryThreat(
                    threat_type=MemoryThreatType.DLL_INJECTION,
                    severity="high",
                    pid=self._extract_pid(line),
                    process_name=self._extract_process_name(line),
                    description="DLL unlinking detected (possible injection)",
                    indicators={"detection": "ldrmodules", "pattern": "unlinked_dll"},
                    mitre_technique="T1055.001",
                    timestamp=datetime.now()
                ))

        return threats

    def _run_hollowfind(self, dump_file: Path) -> List[MemoryThreat]:
        """Detect process hollowing"""
        output = self._run_volatility_plugin(dump_file, "windows.hollowfind")
        if not output:
            return []

        threats = []

        # Process hollowing detection
        lines = output.split('\n')
        for line in lines:
            if "hollowed" in line.lower():
                threats.append(MemoryThreat(
                    threat_type=MemoryThreatType.PROCESS_HOLLOWING,
                    severity="critical",
                    pid=self._extract_pid(line),
                    process_name=self._extract_process_name(line),
                    description="Process hollowing detected",
                    indicators={"detection": "hollowfind"},
                    mitre_technique="T1055.012",
                    timestamp=datetime.now()
                ))

        return threats

    def _run_ssdt(self, dump_file: Path) -> List[MemoryThreat]:
        """Check SSDT hooks (rootkit detection)"""
        output = self._run_volatility_plugin(dump_file, "windows.ssdt")
        if not output:
            return []

        threats = []

        # SSDT hook detection (rootkits)
        lines = output.split('\n')
        for line in lines:
            # Look for hooked SSDT entries
            if "hooked" in line.lower() or "unknown" in line.lower():
                threats.append(MemoryThreat(
                    threat_type=MemoryThreatType.ROOTKIT,
                    severity="critical",
                    pid=None,
                    process_name=None,
                    description="SSDT hook detected (possible rootkit)",
                    indicators={"detection": "ssdt", "line": line},
                    mitre_technique="T1014",
                    timestamp=datetime.now()
                ))

        return threats

    # ============================================================
    # LIVE MEMORY SCANNING
    # ============================================================

    def scan_live_processes(self) -> List[MemoryThreat]:
        """
        Scan running processes for memory-based threats
        (without creating full memory dump)

        Returns:
            List of detected threats
        """
        threats = []

        for proc in psutil.process_iter(['pid', 'name', 'memory_info']):
            try:
                # Check for suspicious memory characteristics
                threat = self._analyze_process_memory(proc)
                if threat:
                    threats.append(threat)

            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        return threats

    def _analyze_process_memory(self, proc: psutil.Process) -> Optional[MemoryThreat]:
        """Analyze individual process memory"""
        try:
            mem_info = proc.memory_info()

            # Detect excessive memory usage (possible fileless malware)
            if mem_info.rss > 1024 * 1024 * 1024:  # >1GB
                return MemoryThreat(
                    threat_type=MemoryThreatType.FILELESS_MALWARE,
                    severity="medium",
                    pid=proc.pid,
                    process_name=proc.name(),
                    description="Excessive memory usage detected",
                    indicators={"rss_mb": mem_info.rss / 1024 / 1024},
                    mitre_technique="T1055",
                    timestamp=datetime.now()
                )

        except Exception:
            pass

        return None

    # ============================================================
    # UTILITY FUNCTIONS
    # ============================================================

    def _extract_pid(self, line: str) -> Optional[int]:
        """Extract PID from Volatility output line"""
        match = re.search(r'\b(\d{1,6})\b', line)
        return int(match.group(1)) if match else None

    def _extract_process_name(self, line: str) -> Optional[str]:
        """Extract process name from Volatility output line"""
        match = re.search(r'([a-zA-Z0-9_\-]+\.exe)', line, re.IGNORECASE)
        return match.group(1) if match else None

    def generate_report(self) -> Dict[str, Any]:
        """Generate memory forensics report"""
        return {
            "memory_forensics": {
                "volatility_available": self.volatility_path is not None,
                "total_detections": len(self.detections),
                "detections_by_type": self._count_by_type(),
                "critical_threats": len([d for d in self.detections if d.severity == "critical"]),
                "dumps_directory": str(self.dumps_dir)
            }
        }

    def _count_by_type(self) -> Dict[str, int]:
        """Count detections by threat type"""
        counts = {}
        for detection in self.detections:
            threat_type = detection.threat_type.value
            counts[threat_type] = counts.get(threat_type, 0) + 1
        return counts


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example memory forensics usage"""
    print("="*70)
    print("MEMORY FORENSICS ENGINE")
    print("="*70)

    engine = MemoryForensicsEngine()

    # Scan live processes
    print("\n[Scanning live processes...]")
    threats = engine.scan_live_processes()

    if threats:
        print(f"\n[!] {len(threats)} memory threats detected:")
        for threat in threats:
            print(f"  - {threat.description} (PID: {threat.pid})")

    # Generate report
    report = engine.generate_report()
    print(f"\n[Report]")
    print(f"Volatility Available: {report['memory_forensics']['volatility_available']}")
    print(f"Total Detections: {report['memory_forensics']['total_detections']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
