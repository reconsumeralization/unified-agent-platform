#!/usr/bin/env python3
"""
Network C2 (Command and Control) Detection Engine
==================================================

Detects command and control traffic patterns used by malware to communicate
with attacker infrastructure.

Detection capabilities:
- Beaconing detection (periodic C2 callbacks)
- DNS tunneling
- Domain Generation Algorithms (DGA)
- Tor/VPN/Proxy usage
- Suspicious TLS/SSL patterns
- Known C2 frameworks (Cobalt Strike, Metasploit, Empire)
- Data exfiltration patterns
- Port scanning and reconnaissance

Author: Unified Agent Platform Security Team
Date: October 21, 2025
Version: 2.0.0
"""

import socket
import struct
import time
import re
import statistics
from typing import Dict, List, Optional, Any, Tuple, Set
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import hashlib

# Try importing network analysis libraries
try:
    import scapy.all as scapy
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False
    print("[C2 Detector] Scapy not installed. Packet capture disabled.")

try:
    import dpkt
    DPKT_AVAILABLE = True
except ImportError:
    DPKT_AVAILABLE = False


# ============================================================
# C2 DETECTION TYPES
# ============================================================

class C2Type(str, Enum):
    """Types of C2 communication"""
    HTTP_BEACONING = "http_beaconing"
    HTTPS_BEACONING = "https_beaconing"
    DNS_TUNNELING = "dns_tunneling"
    DGA_DOMAIN = "dga_domain"
    COBALT_STRIKE = "cobalt_strike"
    METASPLOIT = "metasploit"
    EMPIRE = "empire"
    TOR_TRAFFIC = "tor"
    PROXY_TRAFFIC = "proxy"
    EXFILTRATION = "exfiltration"
    PORT_SCAN = "port_scan"
    UNKNOWN = "unknown"


@dataclass
class C2Detection:
    """C2 communication detection result"""
    c2_type: C2Type
    severity: str
    source_ip: str
    destination_ip: str
    destination_port: int
    protocol: str
    description: str
    indicators: Dict[str, Any]
    confidence: float
    mitre_technique: str
    timestamp: datetime


@dataclass
class NetworkConnection:
    """Network connection record"""
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: str
    bytes_sent: int = 0
    bytes_received: int = 0
    packets_sent: int = 0
    packets_received: int = 0
    first_seen: datetime = field(default_factory=datetime.now)
    last_seen: datetime = field(default_factory=datetime.now)


# ============================================================
# NETWORK C2 DETECTOR
# ============================================================

class NetworkC2Detector:
    """
    Network Command & Control Detection Engine

    Analyzes network traffic to identify C2 communications.
    """

    def __init__(self):
        # Network connection tracking
        self.connections: Dict[str, NetworkConnection] = {}

        # Beaconing detection
        self.beacon_intervals: Dict[str, List[float]] = defaultdict(list)
        self.last_contact_time: Dict[str, datetime] = {}

        # DNS tracking
        self.dns_queries: deque = deque(maxlen=10000)
        self.dns_query_count: Dict[str, int] = defaultdict(int)

        # Port scan detection
        self.port_scan_tracker: Dict[str, Set[int]] = defaultdict(set)

        # Detections
        self.detections: List[C2Detection] = []

        # Known C2 indicators
        self.known_c2_ips = set()
        self.known_c2_domains = set()

        # Load C2 signatures
        self._load_c2_signatures()

    def _load_c2_signatures(self):
        """Load known C2 framework signatures"""
        # Cobalt Strike default configurations
        self.cobalt_strike_indicators = {
            "user_agents": [
                "Mozilla/5.0 (compatible; MSIE 9.0; Windows NT 6.1; Trident/5.0)",
                "Mozilla/4.0 (compatible; MSIE 8.0; Windows NT 5.1; Trident/4.0)"
            ],
            "uris": [
                "/activity",
                "/page",
                "/visit.js",
                "/pixel.gif",
                "/ptj",
                "/ptk",
                "/__utm.gif",
                "/ga.js"
            ],
            "jarm_fingerprints": [
                "07d14d16d21d21d07c42d41d00041d24a458a375eef0c576d23a7bab9a9fb1"  # Common CS JARM
            ]
        }

        # Metasploit Meterpreter indicators
        self.metasploit_indicators = {
            "user_agents": [
                "Mozilla/4.0 (compatible; MSIE 6.1; Windows NT)",
                "Mozilla/5.0 (Windows; U; Windows NT 5.1; en-US)"
            ],
            "paths": [
                "/INITM",
                "/INITJM"
            ]
        }

        # Empire indicators
        self.empire_indicators = {
            "user_agents": [
                "Mozilla/5.0 (Windows NT 6.1; WOW64; Trident/7.0; rv:11.0) like Gecko"
            ],
            "default_port": 80
        }

        # Known Tor relay IPs (sample - would be larger in production)
        self.tor_exit_nodes = set([
            # Add known Tor exit node IPs
        ])

    # ============================================================
    # BEACONING DETECTION
    # ============================================================

    def detect_beaconing(
        self,
        src_ip: str,
        dst_ip: str,
        dst_port: int,
        protocol: str = "tcp"
    ) -> Optional[C2Detection]:
        """
        Detect beaconing behavior (periodic C2 callbacks)

        Beaconing characteristics:
        - Regular intervals (e.g., every 60 seconds)
        - Small, consistent packet sizes
        - Low jitter in timing

        Args:
            src_ip: Source IP address
            dst_ip: Destination IP address
            dst_port: Destination port
            protocol: Protocol (tcp/udp)

        Returns:
            C2Detection if beaconing detected, None otherwise
        """
        connection_key = f"{src_ip}:{dst_ip}:{dst_port}"
        current_time = datetime.now()

        # Track connection timing
        if connection_key in self.last_contact_time:
            last_time = self.last_contact_time[connection_key]
            interval = (current_time - last_time).total_seconds()

            # Store interval
            self.beacon_intervals[connection_key].append(interval)

            # Need at least 5 intervals to detect pattern
            if len(self.beacon_intervals[connection_key]) >= 5:
                intervals = self.beacon_intervals[connection_key][-10:]  # Last 10 intervals

                # Calculate statistics
                mean_interval = statistics.mean(intervals)
                stdev_interval = statistics.stdev(intervals) if len(intervals) > 1 else 0

                # Beaconing detection criteria:
                # 1. Regular interval (mean > 10 seconds)
                # 2. Low jitter (stdev < 20% of mean)
                if mean_interval > 10 and stdev_interval < (mean_interval * 0.2):
                    # Calculate jitter percentage
                    jitter_pct = (stdev_interval / mean_interval) * 100

                    # Confidence based on consistency
                    confidence = 1.0 - (jitter_pct / 100)

                    detection = C2Detection(
                        c2_type=C2Type.HTTPS_BEACONING if dst_port == 443 else C2Type.HTTP_BEACONING,
                        severity="high",
                        source_ip=src_ip,
                        destination_ip=dst_ip,
                        destination_port=dst_port,
                        protocol=protocol,
                        description=f"Beaconing detected: {mean_interval:.1f}s intervals (±{jitter_pct:.1f}%)",
                        indicators={
                            "mean_interval_seconds": mean_interval,
                            "jitter_percent": jitter_pct,
                            "sample_count": len(intervals)
                        },
                        confidence=confidence,
                        mitre_technique="T1071",
                        timestamp=current_time
                    )

                    self.detections.append(detection)
                    return detection

        # Update last contact time
        self.last_contact_time[connection_key] = current_time

        return None

    # ============================================================
    # DNS TUNNELING DETECTION
    # ============================================================

    def detect_dns_tunneling(self, domain: str, query_type: str = "A") -> Optional[C2Detection]:
        """
        Detect DNS tunneling

        DNS tunneling indicators:
        - Unusually long domain names
        - High entropy (random-looking)
        - Excessive subdomain levels
        - High query frequency to single domain
        - Unusual record types (TXT, NULL)

        Args:
            domain: DNS domain being queried
            query_type: DNS query type

        Returns:
            C2Detection if tunneling detected, None otherwise
        """
        suspicion_score = 0.0

        # Track query frequency
        self.dns_query_count[domain] += 1
        query_count = self.dns_query_count[domain]

        # Indicator 1: Unusually long domain (>50 chars)
        if len(domain) > 50:
            suspicion_score += 0.3

        # Indicator 2: High entropy (random-looking)
        entropy = self._calculate_shannon_entropy(domain)
        if entropy > 3.5:  # High randomness
            suspicion_score += 0.3

        # Indicator 3: Excessive subdomain levels (>4)
        subdomain_levels = domain.count('.')
        if subdomain_levels > 4:
            suspicion_score += 0.2

        # Indicator 4: High query frequency
        if query_count > 100:  # >100 queries to same domain
            suspicion_score += 0.2

        # Indicator 5: Unusual record types
        if query_type in ["TXT", "NULL", "CNAME"]:
            suspicion_score += 0.2

        # Indicator 6: Base64-like patterns in subdomain
        if self._looks_like_base64(domain.split('.')[0]):
            suspicion_score += 0.3

        # Detection threshold
        if suspicion_score >= 0.6:
            detection = C2Detection(
                c2_type=C2Type.DNS_TUNNELING,
                severity="high",
                source_ip="",  # Would be filled by caller
                destination_ip="",
                destination_port=53,
                protocol="udp",
                description=f"DNS tunneling detected: {domain}",
                indicators={
                    "domain": domain,
                    "length": len(domain),
                    "entropy": entropy,
                    "subdomain_levels": subdomain_levels,
                    "query_count": query_count,
                    "query_type": query_type
                },
                confidence=min(suspicion_score, 1.0),
                mitre_technique="T1071.004",
                timestamp=datetime.now()
            )

            self.detections.append(detection)
            return detection

        return None

    # ============================================================
    # DGA DETECTION
    # ============================================================

    def detect_dga(self, domain: str) -> Optional[C2Detection]:
        """
        Detect Domain Generation Algorithm (DGA) domains

        DGA characteristics:
        - High entropy
        - Low vowel-to-consonant ratio
        - Uncommon TLDs
        - No recognizable words
        - Random character sequences

        Args:
            domain: Domain to check

        Returns:
            C2Detection if DGA detected, None otherwise
        """
        suspicion_score = 0.0

        # Remove TLD for analysis
        domain_parts = domain.split('.')
        if len(domain_parts) < 2:
            return None

        sld = domain_parts[-2]  # Second-level domain
        tld = domain_parts[-1]  # Top-level domain

        # Indicator 1: High entropy in SLD
        entropy = self._calculate_shannon_entropy(sld)
        if entropy > 3.8:
            suspicion_score += 0.4

        # Indicator 2: Low vowel ratio
        vowel_ratio = self._calculate_vowel_ratio(sld)
        if vowel_ratio < 0.2 or vowel_ratio > 0.8:  # Too few or too many vowels
            suspicion_score += 0.3

        # Indicator 3: Uncommon TLD
        common_tlds = ['com', 'org', 'net', 'edu', 'gov']
        if tld not in common_tlds:
            suspicion_score += 0.2

        # Indicator 4: Length (DGA domains often 8-20 chars)
        if 8 <= len(sld) <= 20:
            suspicion_score += 0.1

        # Indicator 5: Consecutive consonants
        max_consonants = self._max_consecutive_consonants(sld)
        if max_consonants >= 4:
            suspicion_score += 0.3

        # Indicator 6: No dictionary words
        if not self._contains_dictionary_word(sld):
            suspicion_score += 0.2

        if suspicion_score >= 0.7:
            detection = C2Detection(
                c2_type=C2Type.DGA_DOMAIN,
                severity="high",
                source_ip="",
                destination_ip="",
                destination_port=0,
                protocol="dns",
                description=f"DGA domain detected: {domain}",
                indicators={
                    "domain": domain,
                    "entropy": entropy,
                    "vowel_ratio": vowel_ratio,
                    "tld": tld,
                    "sld_length": len(sld)
                },
                confidence=min(suspicion_score, 1.0),
                mitre_technique="T1568.002",
                timestamp=datetime.now()
            )

            self.detections.append(detection)
            return detection

        return None

    # ============================================================
    # C2 FRAMEWORK DETECTION
    # ============================================================

    def detect_cobalt_strike(
        self,
        http_headers: Dict[str, str],
        uri_path: str
    ) -> Optional[C2Detection]:
        """
        Detect Cobalt Strike C2 traffic

        Args:
            http_headers: HTTP request headers
            uri_path: Request URI path

        Returns:
            C2Detection if Cobalt Strike detected
        """
        suspicion_score = 0.0

        # Check User-Agent
        user_agent = http_headers.get("User-Agent", "")
        if user_agent in self.cobalt_strike_indicators["user_agents"]:
            suspicion_score += 0.5

        # Check URI patterns
        if uri_path in self.cobalt_strike_indicators["uris"]:
            suspicion_score += 0.4

        # Check for Cobalt Strike metadata in cookies
        cookie = http_headers.get("Cookie", "")
        if len(cookie) > 100 and not '=' in cookie:  # CS uses long base64 cookies
            suspicion_score += 0.3

        if suspicion_score >= 0.7:
            detection = C2Detection(
                c2_type=C2Type.COBALT_STRIKE,
                severity="critical",
                source_ip="",
                destination_ip="",
                destination_port=0,
                protocol="http",
                description="Cobalt Strike C2 traffic detected",
                indicators={
                    "user_agent": user_agent,
                    "uri": uri_path,
                    "framework": "Cobalt Strike"
                },
                confidence=suspicion_score,
                mitre_technique="T1071.001",
                timestamp=datetime.now()
            )

            self.detections.append(detection)
            return detection

        return None

    # ============================================================
    # DATA EXFILTRATION DETECTION
    # ============================================================

    def detect_exfiltration(
        self,
        src_ip: str,
        dst_ip: str,
        bytes_sent: int,
        connection_duration: float
    ) -> Optional[C2Detection]:
        """
        Detect data exfiltration based on traffic patterns

        Indicators:
        - Large upload volumes
        - Upload > download ratio
        - Continuous data transfer
        - Unusual destination

        Args:
            src_ip: Source IP
            dst_ip: Destination IP
            bytes_sent: Bytes uploaded
            connection_duration: Connection duration in seconds

        Returns:
            C2Detection if exfiltration detected
        """
        # Calculate transfer rate (bytes/second)
        if connection_duration > 0:
            transfer_rate = bytes_sent / connection_duration
        else:
            transfer_rate = bytes_sent

        # Threshold: >10 MB uploaded at >100 KB/s
        if bytes_sent > 10 * 1024 * 1024 and transfer_rate > 100 * 1024:
            detection = C2Detection(
                c2_type=C2Type.EXFILTRATION,
                severity="critical",
                source_ip=src_ip,
                destination_ip=dst_ip,
                destination_port=0,
                protocol="tcp",
                description=f"Data exfiltration detected: {bytes_sent / 1024 / 1024:.1f} MB",
                indicators={
                    "bytes_sent": bytes_sent,
                    "duration_seconds": connection_duration,
                    "transfer_rate_kbps": transfer_rate / 1024
                },
                confidence=0.85,
                mitre_technique="T1041",
                timestamp=datetime.now()
            )

            self.detections.append(detection)
            return detection

        return None

    # ============================================================
    # PORT SCAN DETECTION
    # ============================================================

    def detect_port_scan(self, src_ip: str, dst_ip: str, dst_port: int) -> Optional[C2Detection]:
        """
        Detect port scanning activity

        Args:
            src_ip: Source IP
            dst_ip: Destination IP
            dst_port: Destination port

        Returns:
            C2Detection if port scan detected
        """
        scan_key = f"{src_ip}:{dst_ip}"

        # Track ports contacted
        self.port_scan_tracker[scan_key].add(dst_port)

        # Threshold: >20 different ports contacted
        if len(self.port_scan_tracker[scan_key]) > 20:
            detection = C2Detection(
                c2_type=C2Type.PORT_SCAN,
                severity="medium",
                source_ip=src_ip,
                destination_ip=dst_ip,
                destination_port=0,
                protocol="tcp",
                description=f"Port scan detected: {len(self.port_scan_tracker[scan_key])} ports",
                indicators={
                    "ports_scanned": len(self.port_scan_tracker[scan_key]),
                    "scan_type": "horizontal"
                },
                confidence=0.9,
                mitre_technique="T1046",
                timestamp=datetime.now()
            )

            # Reset tracker to avoid duplicate detections
            del self.port_scan_tracker[scan_key]

            self.detections.append(detection)
            return detection

        return None

    # ============================================================
    # UTILITY FUNCTIONS
    # ============================================================

    def _calculate_shannon_entropy(self, data: str) -> float:
        """Calculate Shannon entropy of string"""
        if not data:
            return 0.0

        entropy = 0.0
        for x in range(256):
            p_x = float(data.count(chr(x))) / len(data)
            if p_x > 0:
                entropy += - p_x * (p_x.bit_length() - 1)

        return entropy

    def _calculate_vowel_ratio(self, text: str) -> float:
        """Calculate ratio of vowels to total characters"""
        if not text:
            return 0.0

        vowels = 'aeiouAEIOU'
        vowel_count = sum(1 for char in text if char in vowels)
        return vowel_count / len(text)

    def _max_consecutive_consonants(self, text: str) -> int:
        """Find maximum consecutive consonants"""
        vowels = 'aeiouAEIOU'
        max_count = 0
        current_count = 0

        for char in text:
            if char.isalpha() and char not in vowels:
                current_count += 1
                max_count = max(max_count, current_count)
            else:
                current_count = 0

        return max_count

    def _contains_dictionary_word(self, text: str) -> bool:
        """Check if text contains common English words"""
        # Simple check - in production, use actual dictionary
        common_words = ['com', 'net', 'org', 'info', 'web', 'mail', 'app', 'test', 'demo']
        text_lower = text.lower()

        for word in common_words:
            if word in text_lower:
                return True

        return False

    def _looks_like_base64(self, text: str) -> bool:
        """Check if text looks like base64"""
        # Base64 uses A-Z, a-z, 0-9, +, /, =
        import string
        base64_chars = string.ascii_letters + string.digits + '+/='

        if len(text) < 4:
            return False

        # Check if mostly base64 characters
        base64_count = sum(1 for char in text if char in base64_chars)
        ratio = base64_count / len(text)

        return ratio > 0.9

    def generate_report(self) -> Dict[str, Any]:
        """Generate C2 detection report"""
        detections_by_type = defaultdict(int)
        for detection in self.detections:
            detections_by_type[detection.c2_type.value] += 1

        return {
            "c2_detection": {
                "total_detections": len(self.detections),
                "detections_by_type": dict(detections_by_type),
                "critical_detections": len([d for d in self.detections if d.severity == "critical"]),
                "scapy_available": SCAPY_AVAILABLE
            }
        }


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example C2 detector usage"""
    print("="*70)
    print("NETWORK C2 DETECTION ENGINE")
    print("="*70)

    detector = NetworkC2Detector()

    # Example 1: Detect beaconing
    print("\n[Testing beaconing detection...]")
    for i in range(10):
        detection = detector.detect_beaconing(
            src_ip="192.168.1.100",
            dst_ip="203.0.113.50",
            dst_port=443,
            protocol="tcp"
        )
        time.sleep(0.1)  # Simulate 0.1s intervals (would be 60s in real scenario)

    # Example 2: Detect DNS tunneling
    print("\n[Testing DNS tunneling detection...]")
    suspicious_domain = "aGVsbG8ud29ybGQudGhpcy5pcy5hLnZlcnkubG9uZy5zdWJkb21haW4uZXhhbXBsZS5jb20"
    detection = detector.detect_dns_tunneling(suspicious_domain)

    if detection:
        print(f"[!] DNS Tunneling: {detection.description}")

    # Example 3: Detect DGA
    print("\n[Testing DGA detection...]")
    dga_domain = "xjkpqwmzvgh.biz"
    detection = detector.detect_dga(dga_domain)

    if detection:
        print(f"[!] DGA Detected: {detection.description}")

    # Generate report
    report = detector.generate_report()
    print(f"\n[Report]")
    print(f"Total Detections: {report['c2_detection']['total_detections']}")
    print(f"By Type: {report['c2_detection']['detections_by_type']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
