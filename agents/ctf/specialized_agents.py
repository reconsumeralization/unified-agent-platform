#!/usr/bin/env python3
"""
CTF Specialized Agents Collection
==================================

Collection of specialized CTF solving agents:
- Binary Exploitation (PWN)
- Reverse Engineering
- Forensics
- Steganography
- OSINT

Author: Unified Agent Platform CTF Team
Date: October 21, 2025
Version: 1.0.0
"""

import subprocess
import re
import os
from typing import Dict, List, Optional, Any
from pathlib import Path


# ============================================================
# BINARY EXPLOITATION AGENT
# ============================================================

class BinaryExploitAgent:
    """Binary Exploitation (PWN) Agent"""

    def __init__(self):
        self.name = "BinaryExploitAgent"

    def get_solving_methods(self) -> List[str]:
        return [
            "buffer_overflow_basic",
            "format_string",
            "rop_chain",
            "ret2libc",
            "shellcode_injection",
            "heap_overflow",
            "use_after_free",
            "integer_overflow",
            "strings_analysis",
            "ltrace_analysis",
            "strace_analysis"
        ]

    def solve(self, challenge, method: str, timeout: int) -> Optional[Dict[str, Any]]:
        method_func = getattr(self, f"_{method}", None)
        if not method_func:
            return None

        try:
            return method_func(challenge, timeout)
        except:
            return None

    def _strings_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Extract strings from binary"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["strings", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.95,
                    "method": "strings_analysis"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _ltrace_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Analyze library calls"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["ltrace", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout + result.stderr)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "ltrace_analysis"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _strace_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Analyze system calls"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["strace", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout + result.stderr)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "strace_analysis"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _buffer_overflow_basic(self, challenge, timeout: int) -> Optional[Dict]:
        """Basic buffer overflow detection"""
        # Placeholder - would use pwntools
        return None

    def _format_string(self, challenge, timeout: int) -> Optional[Dict]:
        """Format string vulnerability"""
        # Placeholder - would use pwntools
        return None

    def _rop_chain(self, challenge, timeout: int) -> Optional[Dict]:
        """ROP chain exploitation"""
        # Placeholder - would use ROPgadget + pwntools
        return None

    def _ret2libc(self, challenge, timeout: int) -> Optional[Dict]:
        """Return-to-libc attack"""
        # Placeholder
        return None

    def _shellcode_injection(self, challenge, timeout: int) -> Optional[Dict]:
        """Shellcode injection"""
        # Placeholder
        return None

    def _heap_overflow(self, challenge, timeout: int) -> Optional[Dict]:
        """Heap overflow exploitation"""
        # Placeholder
        return None

    def _use_after_free(self, challenge, timeout: int) -> Optional[Dict]:
        """Use-after-free exploitation"""
        # Placeholder
        return None

    def _integer_overflow(self, challenge, timeout: int) -> Optional[Dict]:
        """Integer overflow exploitation"""
        # Placeholder
        return None

    def _extract_flag(self, text: str) -> Optional[str]:
        flag_patterns = [
            r'flag\{[^}]+\}',
            r'FLAG\{[^}]+\}',
            r'CTF\{[^}]+\}'
        ]
        for pattern in flag_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None


# ============================================================
# REVERSE ENGINEERING AGENT
# ============================================================

class ReverseEngineeringAgent:
    """Reverse Engineering Agent"""

    def __init__(self):
        self.name = "ReverseEngineeringAgent"

    def get_solving_methods(self) -> List[str]:
        return [
            "strings_search",
            "ghidra_decompile",
            "radare2_analysis",
            "objdump_disassemble",
            "file_identification",
            "packed_binary_detection",
            "upx_unpack",
            "dotnet_decompile",
            "java_decompile",
            "python_decompile"
        ]

    def solve(self, challenge, method: str, timeout: int) -> Optional[Dict[str, Any]]:
        method_func = getattr(self, f"_{method}", None)
        if not method_func:
            return None

        try:
            return method_func(challenge, timeout)
        except:
            return None

    def _strings_search(self, challenge, timeout: int) -> Optional[Dict]:
        """Search for strings in binary"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["strings", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.95,
                    "method": "strings_search"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _file_identification(self, challenge, timeout: int) -> Optional[Dict]:
        """Identify file type"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["file", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.8,
                    "method": "file_identification"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _objdump_disassemble(self, challenge, timeout: int) -> Optional[Dict]:
        """Disassemble with objdump"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["objdump", "-d", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.85,
                    "method": "objdump_disassemble"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _upx_unpack(self, challenge, timeout: int) -> Optional[Dict]:
        """Unpack UPX-packed binary"""
        if not challenge.files:
            return None

        try:
            # Check if UPX packed
            file_path = Path(challenge.files[0])
            unpacked_path = file_path.parent / f"{file_path.name}.unpacked"

            subprocess.run(
                ["upx", "-d", str(file_path), "-o", str(unpacked_path)],
                capture_output=True,
                timeout=timeout
            )

            # Search in unpacked binary
            result = subprocess.run(
                ["strings", str(unpacked_path)],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "upx_unpack"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _ghidra_decompile(self, challenge, timeout: int) -> Optional[Dict]:
        """Decompile with Ghidra"""
        # Placeholder - would require Ghidra headless analyzer
        return None

    def _radare2_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Analyze with radare2"""
        # Placeholder - would use r2pipe
        return None

    def _dotnet_decompile(self, challenge, timeout: int) -> Optional[Dict]:
        """Decompile .NET binary"""
        # Placeholder - would use dnSpy or ILSpy
        return None

    def _java_decompile(self, challenge, timeout: int) -> Optional[Dict]:
        """Decompile Java .class files"""
        # Placeholder - would use JAD or Procyon
        return None

    def _python_decompile(self, challenge, timeout: int) -> Optional[Dict]:
        """Decompile Python .pyc files"""
        # Placeholder - would use uncompyle6
        return None

    def _packed_binary_detection(self, challenge, timeout: int) -> Optional[Dict]:
        """Detect packed binaries"""
        return None

    def _extract_flag(self, text: str) -> Optional[str]:
        flag_patterns = [r'flag\{[^}]+\}', r'FLAG\{[^}]+\}', r'CTF\{[^}]+\}']
        for pattern in flag_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None


# ============================================================
# FORENSICS AGENT
# ============================================================

class ForensicsAgent:
    """Forensics Analysis Agent"""

    def __init__(self):
        self.name = "ForensicsAgent"

    def get_solving_methods(self) -> List[str]:
        return [
            "strings_extraction",
            "exiftool_metadata",
            "binwalk_analysis",
            "foremost_carving",
            "volatility_memory",
            "pcap_analysis",
            "wireshark_secrets",
            "file_signature_check",
            "deleted_file_recovery",
            "disk_image_mount"
        ]

    def solve(self, challenge, method: str, timeout: int) -> Optional[Dict[str, Any]]:
        method_func = getattr(self, f"_{method}", None)
        if not method_func:
            return None

        try:
            return method_func(challenge, timeout)
        except:
            return None

    def _strings_extraction(self, challenge, timeout: int) -> Optional[Dict]:
        """Extract strings from file"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["strings", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.95,
                    "method": "strings_extraction"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _exiftool_metadata(self, challenge, timeout: int) -> Optional[Dict]:
        """Extract metadata with exiftool"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["exiftool", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "exiftool_metadata"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _binwalk_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Analyze file with binwalk"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["binwalk", "-e", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            # Check extracted files
            extracted_dir = Path(challenge.files[0]).parent / "_" + Path(challenge.files[0]).name + ".extracted"

            if extracted_dir.exists():
                for extracted_file in extracted_dir.rglob("*"):
                    if extracted_file.is_file():
                        try:
                            with open(extracted_file, 'r', errors='ignore') as f:
                                content = f.read()
                                flag = self._extract_flag(content)
                                if flag:
                                    return {
                                        "flag": flag,
                                        "confidence": 0.9,
                                        "method": "binwalk_analysis"
                                    }
                        except:
                            continue

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _foremost_carving(self, challenge, timeout: int) -> Optional[Dict]:
        """File carving with foremost"""
        # Placeholder - would use foremost for file carving
        return None

    def _volatility_memory(self, challenge, timeout: int) -> Optional[Dict]:
        """Memory analysis with Volatility"""
        # Placeholder - would use Volatility framework
        return None

    def _pcap_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """PCAP network analysis"""
        if not challenge.files or not challenge.files[0].endswith('.pcap'):
            return None

        try:
            # Use tshark to analyze
            result = subprocess.run(
                ["tshark", "-r", challenge.files[0], "-Y", "http", "-T", "fields", "-e", "http.request.uri"],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.85,
                    "method": "pcap_analysis"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _wireshark_secrets(self, challenge, timeout: int) -> Optional[Dict]:
        """Extract secrets from PCAP"""
        return self._pcap_analysis(challenge, timeout)

    def _file_signature_check(self, challenge, timeout: int) -> Optional[Dict]:
        """Check file signatures"""
        return None

    def _deleted_file_recovery(self, challenge, timeout: int) -> Optional[Dict]:
        """Recover deleted files"""
        return None

    def _disk_image_mount(self, challenge, timeout: int) -> Optional[Dict]:
        """Mount disk image"""
        return None

    def _extract_flag(self, text: str) -> Optional[str]:
        flag_patterns = [r'flag\{[^}]+\}', r'FLAG\{[^}]+\}', r'CTF\{[^}]+\}']
        for pattern in flag_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None


# ============================================================
# STEGANOGRAPHY AGENT
# ============================================================

class SteganographyAgent:
    """Steganography Analysis Agent"""

    def __init__(self):
        self.name = "SteganographyAgent"

    def get_solving_methods(self) -> List[str]:
        return [
            "lsb_extraction",
            "steghide_extract",
            "zsteg_analysis",
            "stegsolve_analysis",
            "outguess_extract",
            "exiftool_check",
            "strings_in_image",
            "hex_dump_analysis",
            "spectral_analysis"
        ]

    def solve(self, challenge, method: str, timeout: int) -> Optional[Dict[str, Any]]:
        method_func = getattr(self, f"_{method}", None)
        if not method_func:
            return None

        try:
            return method_func(challenge, timeout)
        except:
            return None

    def _strings_in_image(self, challenge, timeout: int) -> Optional[Dict]:
        """Extract strings from image"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["strings", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.95,
                    "method": "strings_in_image"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _steghide_extract(self, challenge, timeout: int) -> Optional[Dict]:
        """Extract with steghide"""
        if not challenge.files:
            return None

        common_passwords = ["", "password", "steghide", "secret", "flag"]

        for password in common_passwords:
            try:
                output_file = Path(challenge.files[0]).parent / "extracted.txt"

                cmd = ["steghide", "extract", "-sf", challenge.files[0], "-xf", str(output_file)]
                if password:
                    cmd.extend(["-p", password])
                else:
                    cmd.extend(["-p", ""])

                subprocess.run(cmd, capture_output=True, timeout=timeout)

                if output_file.exists():
                    with open(output_file, 'r', errors='ignore') as f:
                        content = f.read()
                        flag = self._extract_flag(content)
                        if flag:
                            return {
                                "flag": flag,
                                "confidence": 0.95,
                                "method": "steghide_extract",
                                "password": password if password else "(empty)"
                            }

            except (subprocess.TimeoutExpired, FileNotFoundError):
                continue

        return None

    def _zsteg_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Analyze with zsteg"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["zsteg", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "zsteg_analysis"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _lsb_extraction(self, challenge, timeout: int) -> Optional[Dict]:
        """LSB steganography extraction"""
        # Placeholder - would implement LSB extraction
        return None

    def _stegsolve_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """StegSolve analysis"""
        return None

    def _outguess_extract(self, challenge, timeout: int) -> Optional[Dict]:
        """Outguess extraction"""
        return None

    def _exiftool_check(self, challenge, timeout: int) -> Optional[Dict]:
        """Check EXIF metadata"""
        if not challenge.files:
            return None

        try:
            result = subprocess.run(
                ["exiftool", challenge.files[0]],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            flag = self._extract_flag(result.stdout)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "exiftool_check"
                }

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        return None

    def _hex_dump_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Hex dump analysis"""
        return None

    def _spectral_analysis(self, challenge, timeout: int) -> Optional[Dict]:
        """Spectral analysis of audio/image"""
        return None

    def _extract_flag(self, text: str) -> Optional[str]:
        flag_patterns = [r'flag\{[^}]+\}', r'FLAG\{[^}]+\}', r'CTF\{[^}]+\}']
        for pattern in flag_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None


# ============================================================
# OSINT AGENT
# ============================================================

class OSINTAgent:
    """OSINT (Open Source Intelligence) Agent"""

    def __init__(self):
        self.name = "OSINTAgent"

    def get_solving_methods(self) -> List[str]:
        return [
            "google_dorking",
            "whois_lookup",
            "dns_enumeration",
            "reverse_image_search",
            "social_media_search",
            "github_search",
            "wayback_machine",
            "subdomain_enumeration",
            "email_verification",
            "username_enumeration"
        ]

    def solve(self, challenge, method: str, timeout: int) -> Optional[Dict[str, Any]]:
        method_func = getattr(self, f"_{method}", None)
        if not method_func:
            return None

        try:
            return method_func(challenge, timeout)
        except:
            return None

    def _whois_lookup(self, challenge, timeout: int) -> Optional[Dict]:
        """WHOIS domain lookup"""
        # Placeholder - would use whois tool
        return None

    def _dns_enumeration(self, challenge, timeout: int) -> Optional[Dict]:
        """DNS enumeration"""
        # Placeholder - would use dig/nslookup
        return None

    def _google_dorking(self, challenge, timeout: int) -> Optional[Dict]:
        """Google dork searches"""
        # Placeholder - would use Google Custom Search API
        return None

    def _reverse_image_search(self, challenge, timeout: int) -> Optional[Dict]:
        """Reverse image search"""
        # Placeholder
        return None

    def _social_media_search(self, challenge, timeout: int) -> Optional[Dict]:
        """Social media OSINT"""
        # Placeholder
        return None

    def _github_search(self, challenge, timeout: int) -> Optional[Dict]:
        """GitHub repository search"""
        # Placeholder - would use GitHub API
        return None

    def _wayback_machine(self, challenge, timeout: int) -> Optional[Dict]:
        """Wayback Machine archive search"""
        # Placeholder
        return None

    def _subdomain_enumeration(self, challenge, timeout: int) -> Optional[Dict]:
        """Subdomain enumeration"""
        # Placeholder - would use sublist3r or amass
        return None

    def _email_verification(self, challenge, timeout: int) -> Optional[Dict]:
        """Email verification"""
        return None

    def _username_enumeration(self, challenge, timeout: int) -> Optional[Dict]:
        """Username enumeration across platforms"""
        # Placeholder - would use sherlock
        return None
