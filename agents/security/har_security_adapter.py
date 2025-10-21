#!/usr/bin/env python3
"""
HAR Security Scanner Adapter

Adapts existing HAR security scanners to Sentinel Security Orchestrator format.
"""

import json
import sys
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

# Import the existing HAR scanner
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "gemini-cli"))

try:
    from holistic_security_scanner import analyze_html_and_har_consistency, hash_value
except ImportError:
    print("[WARNING] holistic_security_scanner.py not found. HAR scanning disabled.")
    analyze_html_and_har_consistency = None


class HARSecurityAdapter:
    """
    Adapts HAR security scanner output to Sentinel incident format
    """

    def __init__(self):
        self.scanner_available = analyze_html_and_har_consistency is not None

    def scan_har_files(self, har_directory: Path) -> List[Dict[str, Any]]:
        """
        Scan HAR files and return security incidents

        Args:
            har_directory: Directory containing HAR files

        Returns:
            List of security incidents in Sentinel format
        """
        incidents = []

        if not self.scanner_available:
            return incidents

        # Find HAR files
        har_files = list(har_directory.glob("**/*.har")) + list(har_directory.glob("**/*.json"))

        if not har_files:
            return incidents

        # Aggregate entries from all HAR files
        all_entries = []
        for har_file in har_files:
            try:
                with open(har_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    entries = data.get("log", {}).get("entries", [])
                    if not entries and "request" in data:
                        # Single entry format
                        entries = [data]
                    all_entries.extend(entries)
            except Exception as e:
                print(f"[HAR Adapter] Error reading {har_file}: {e}")

        if not all_entries:
            return incidents

        print(f"[HAR Adapter] Analyzing {len(all_entries)} HTTP entries...")

        # Run HAR security analysis
        html_analysis = analyze_html_and_har_consistency(all_entries)

        # Convert to incidents
        for url, report in html_analysis.items():
            if "error" in report:
                continue

            # Check for CSP violations (inline scripts not in CSP)
            csp_violations = [s for s in report.get("inline_scripts", []) if not s.get("is_in_csp")]

            if csp_violations:
                incidents.append({
                    "title": f"CSP Violation: Inline Scripts Not Whitelisted",
                    "description": f"Found {len(csp_violations)} inline scripts not whitelisted in CSP header for {url}",
                    "severity": "high",
                    "category": "Web Security - CSP Violation",
                    "tactics": ["TA0001"],  # Initial Access
                    "techniques": ["T1189"],  # Drive-by Compromise
                    "indicators": [f"sha256-{s['hash']}" for s in csp_violations[:5]],
                    "affected_entities": [url],
                    "evidence": {
                        "violations": csp_violations,
                        "url": url
                    },
                    "remediation_steps": [
                        "Add CSP hashes to Content-Security-Policy header: " +
                        ", ".join([f"'sha256-{s['hash']}'" for s in csp_violations[:3]])
                    ]
                })

            # Check for script inconsistencies (potential XSS or tampering)
            external_analysis = report.get("external_scripts_analysis", {})

            if external_analysis.get("in_html_not_in_har"):
                # Scripts in HTML but not loaded (blocked?)
                blocked_scripts = external_analysis["in_html_not_in_har"]
                incidents.append({
                    "title": f"Blocked External Scripts Detected",
                    "description": f"Found {len(blocked_scripts)} external scripts referenced in HTML but not loaded",
                    "severity": "medium",
                    "category": "Web Security - Resource Loading",
                    "tactics": ["TA0005"],  # Defense Evasion
                    "techniques": ["T1562.001"],  # Impair Defenses
                    "indicators": blocked_scripts[:5],
                    "affected_entities": [url],
                    "evidence": {
                        "blocked_scripts": blocked_scripts,
                        "url": url
                    },
                    "remediation_steps": [
                        "Investigate why scripts were blocked (CSP, network, CORS)",
                        "Verify scripts are from trusted sources"
                    ]
                })

            if external_analysis.get("in_har_not_in_html"):
                # Scripts loaded but not in initial HTML (dynamic loading)
                dynamic_scripts = external_analysis["in_har_not_in_html"]
                incidents.append({
                    "title": f"Dynamically Loaded Scripts Detected",
                    "description": f"Found {len(dynamic_scripts)} scripts loaded dynamically (not in initial HTML)",
                    "severity": "low",
                    "category": "Web Security - Dynamic Loading",
                    "tactics": ["TA0005"],  # Defense Evasion
                    "techniques": ["T1027"],  # Obfuscated Files or Information
                    "indicators": dynamic_scripts[:5],
                    "affected_entities": [url],
                    "evidence": {
                        "dynamic_scripts": dynamic_scripts,
                        "url": url
                    },
                    "remediation_steps": [
                        "Review dynamically loaded scripts for legitimacy",
                        "Consider using Subresource Integrity (SRI) for external scripts"
                    ]
                })

        # Additional HTTP security checks
        incidents.extend(self._check_http_security_headers(all_entries))

        return incidents

    def _check_http_security_headers(self, entries: List[Dict]) -> List[Dict[str, Any]]:
        """Check for missing security headers"""
        incidents = []
        checked_domains = set()

        for entry in entries:
            url = entry.get("request", {}).get("url", "")
            if not url:
                continue

            from urllib.parse import urlparse
            domain = urlparse(url).netloc

            if domain in checked_domains:
                continue
            checked_domains.add(domain)

            response_headers = {
                h.get("name", "").lower(): h.get("value")
                for h in entry.get("response", {}).get("headers", [])
            }

            missing_headers = []
            if "strict-transport-security" not in response_headers:
                missing_headers.append("Strict-Transport-Security (HSTS)")
            if "x-frame-options" not in response_headers and "content-security-policy" not in response_headers:
                missing_headers.append("X-Frame-Options or CSP frame-ancestors")
            if "x-content-type-options" not in response_headers:
                missing_headers.append("X-Content-Type-Options")
            if "content-security-policy" not in response_headers:
                missing_headers.append("Content-Security-Policy")

            if missing_headers:
                incidents.append({
                    "title": f"Missing Security Headers on {domain}",
                    "description": f"Domain {domain} is missing {len(missing_headers)} critical security headers",
                    "severity": "medium",
                    "category": "Web Security - Headers",
                    "tactics": ["TA0001"],  # Initial Access
                    "techniques": ["T1189", "T1190"],  # Drive-by Compromise, Exploit Public-Facing
                    "indicators": missing_headers,
                    "affected_entities": [domain],
                    "evidence": {
                        "missing_headers": missing_headers,
                        "url": url
                    },
                    "remediation_steps": [
                        f"Add {header} header to server configuration"
                        for header in missing_headers[:3]
                    ]
                })

        return incidents
