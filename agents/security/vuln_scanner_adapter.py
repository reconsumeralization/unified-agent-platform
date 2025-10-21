#!/usr/bin/env python3
"""
Vulnerability Scanner Adapter

Adapts existing agent vulnerability scanner to Sentinel format.
"""

import sys
from pathlib import Path
from typing import List, Dict, Any

# Import the existing vulnerability scanner
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent))

try:
    from dataclasses import dataclass
    import ast
    import re

    # Import vulnerability scanner classes
    @dataclass
    class Vulnerability:
        severity: str
        category: str
        description: str
        line_number: int
        code_snippet: str
        recommendation: str

    class AgentVulnerabilityScanner:
        def __init__(self):
            self.vulnerabilities: List[Vulnerability] = []

            self.dangerous_functions = {
                'exec': 'CRITICAL',
                'eval': 'CRITICAL',
                'compile': 'HIGH',
                '__import__': 'HIGH',
                'os.system': 'CRITICAL',
                'subprocess.call': 'HIGH',
                'subprocess.run': 'HIGH',
                'shutil.rmtree': 'HIGH',
                'os.remove': 'MEDIUM',
                'open': 'MEDIUM'
            }

        def scan_file(self, file_path: Path) -> List[Vulnerability]:
            """Scan a Python file for vulnerabilities"""
            self.vulnerabilities = []

            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.splitlines()

                # Parse AST
                try:
                    tree = ast.parse(content)
                    self.scan_ast(tree, lines)
                except SyntaxError:
                    pass

                # Regex-based scans
                self.scan_prompt_injection(lines)
                self.scan_api_keys(lines)

            except Exception as e:
                print(f"Error scanning {file_path}: {e}")

            return self.vulnerabilities

        def scan_ast(self, tree: ast.AST, lines: List[str]):
            """Scan AST for dangerous patterns"""
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    self.check_dangerous_call(node, lines)

        def check_dangerous_call(self, node: ast.Call, lines: List[str]):
            """Check for dangerous function calls"""
            func_name = None

            if isinstance(node, ast.Name):
                func_name = node.id
            elif isinstance(node.func, ast.Attribute):
                if isinstance(node.func.value, ast.Name):
                    func_name = f"{node.func.value.id}.{node.func.attr}"

            if func_name and func_name in self.dangerous_functions:
                severity = self.dangerous_functions[func_name]
                line_num = node.lineno if hasattr(node, 'lineno') else 0

                self.vulnerabilities.append(Vulnerability(
                    severity=severity,
                    category="Dangerous Function",
                    description=f"Use of dangerous function: {func_name}",
                    line_number=line_num,
                    code_snippet=lines[line_num-1] if line_num > 0 and line_num <= len(lines) else "",
                    recommendation=f"Replace {func_name} with safe alternative"
                ))

        def scan_prompt_injection(self, lines: List[str]):
            """Scan for prompt injection vulnerabilities"""
            injection_patterns = [
                r'user[_\s]input.*llm',
                r'input.*agent\.run',
                r'query.*execute'
            ]

            for i, line in enumerate(lines):
                for pattern in injection_patterns:
                    if re.search(pattern, line, re.IGNORECASE):
                        self.vulnerabilities.append(Vulnerability(
                            severity="HIGH",
                            category="Prompt Injection",
                            description="Potential prompt injection vulnerability",
                            line_number=i+1,
                            code_snippet=line,
                            recommendation="Sanitize user input before passing to LLM"
                        ))

        def scan_api_keys(self, lines: List[str]):
            """Scan for exposed API keys"""
            api_key_patterns = [
                r'api[_\s]?key\s*=\s*["\'][\w-]{20,}["\']',
                r'sk-proj-\w+',
                r'OPENAI_API_KEY\s*=\s*["\']'
            ]

            for i, line in enumerate(lines):
                for pattern in api_key_patterns:
                    if re.search(pattern, line):
                        self.vulnerabilities.append(Vulnerability(
                            severity="CRITICAL",
                            category="API Key Exposure",
                            description="Hardcoded API key detected",
                            line_number=i+1,
                            code_snippet=line[:50] + "...",
                            recommendation="Use environment variables for API keys"
                        ))

except ImportError:
    print("[WARNING] Vulnerability scanner dependencies not available")
    AgentVulnerabilityScanner = None


class VulnScannerAdapter:
    """
    Adapts vulnerability scanner output to Sentinel incident format
    """

    def __init__(self):
        self.scanner_available = AgentVulnerabilityScanner is not None

    def scan_codebase(self, code_directory: Path) -> List[Dict[str, Any]]:
        """
        Scan codebase for vulnerabilities

        Args:
            code_directory: Directory containing Python code

        Returns:
            List of security incidents in Sentinel format
        """
        incidents = []

        if not self.scanner_available:
            return incidents

        scanner = AgentVulnerabilityScanner()

        # Find all Python files
        python_files = list(code_directory.glob("**/*.py"))

        if not python_files:
            return incidents

        print(f"[Vuln Adapter] Scanning {len(python_files)} Python files...")

        # Scan each file
        all_vulns = []
        for py_file in python_files:
            try:
                vulns = scanner.scan_file(py_file)
                for vuln in vulns:
                    all_vulns.append((py_file, vuln))
            except Exception as e:
                print(f"[Vuln Adapter] Error scanning {py_file}: {e}")

        # Convert to incidents
        severity_map = {
            "CRITICAL": "critical",
            "HIGH": "high",
            "MEDIUM": "medium",
            "LOW": "low"
        }

        # Group by severity
        for file_path, vuln in all_vulns:
            incident_severity = severity_map.get(vuln.severity, "medium")

            # Map to MITRE ATT&CK
            tactics, techniques = self._map_vuln_to_mitre(vuln.category)

            incidents.append({
                "title": f"{vuln.category}: {vuln.description}",
                "description": f"Vulnerability found in {file_path.name}:{vuln.line_number}\n{vuln.recommendation}",
                "severity": incident_severity,
                "category": f"Code Vulnerability - {vuln.category}",
                "tactics": tactics,
                "techniques": techniques,
                "indicators": [
                    f"File: {file_path.relative_to(code_directory)}",
                    f"Line: {vuln.line_number}",
                    vuln.code_snippet[:100]
                ],
                "affected_entities": [str(file_path.name)],
                "evidence": {
                    "file": str(file_path),
                    "line_number": vuln.line_number,
                    "code_snippet": vuln.code_snippet,
                    "category": vuln.category
                },
                "remediation_steps": [vuln.recommendation]
            })

        return incidents

    def _map_vuln_to_mitre(self, category: str) -> tuple:
        """Map vulnerability category to MITRE ATT&CK"""
        tactics = []
        techniques = []

        if "Dangerous Function" in category:
            tactics.append("TA0002")  # Execution
            techniques.append("T1059")  # Command and Scripting Interpreter

        if "Prompt Injection" in category:
            tactics.append("TA0001")  # Initial Access
            techniques.append("T1190")  # Exploit Public-Facing Application

        if "API Key" in category:
            tactics.append("TA0006")  # Credential Access
            techniques.append("T1552.001")  # Unsecured Credentials: Credentials In Files

        return tactics, techniques
