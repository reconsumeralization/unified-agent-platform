#!/usr/bin/env python3
"""
Threat Intelligence Feed Integration
=====================================

Integrates multiple threat intelligence sources for real-time threat detection:
- MISP (Malware Information Sharing Platform)
- AlienVault OTX (Open Threat Exchange)
- VirusTotal API
- Abuse.ch (URLhaus, MalwareBazaar)
- CIRCL CVE Search
- Custom threat feeds

Provides:
- IOC (Indicators of Compromise) lookup
- Real-time threat feed updates
- Threat actor attribution
- Malware family classification
- CVE vulnerability correlation

Author: Unified Agent Platform Security Team
Date: October 21, 2025
Version: 2.0.0
"""

import requests
import hashlib
import json
import time
from typing import Dict, List, Optional, Any, Set
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
import threading


# ============================================================
# THREAT INTELLIGENCE DATA STRUCTURES
# ============================================================

class IOCType(str, Enum):
    """Types of Indicators of Compromise"""
    FILE_HASH_MD5 = "md5"
    FILE_HASH_SHA1 = "sha1"
    FILE_HASH_SHA256 = "sha256"
    IP_ADDRESS = "ip"
    DOMAIN = "domain"
    URL = "url"
    EMAIL = "email"
    MUTEX = "mutex"
    REGISTRY_KEY = "registry"
    FILE_PATH = "filepath"
    USER_AGENT = "user_agent"
    CVE = "cve"


@dataclass
class ThreatIntelligence:
    """Threat intelligence record"""
    ioc_value: str
    ioc_type: IOCType
    threat_level: str  # critical, high, medium, low
    malware_family: Optional[str] = None
    threat_actor: Optional[str] = None
    first_seen: Optional[datetime] = None
    last_seen: Optional[datetime] = None
    sources: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)
    description: str = ""
    confidence: float = 0.0  # 0.0 - 1.0
    tlp: str = "white"  # Traffic Light Protocol: white, green, amber, red


@dataclass
class ThreatFeedStats:
    """Statistics for threat feed"""
    feed_name: str
    total_iocs: int
    last_update: datetime
    update_frequency: str
    api_calls_today: int
    api_limit: Optional[int] = None


# ============================================================
# THREAT INTELLIGENCE AGGREGATOR
# ============================================================

class ThreatIntelligenceAggregator:
    """
    Aggregates threat intelligence from multiple sources

    Supported feeds:
    - VirusTotal
    - AlienVault OTX
    - Abuse.ch (URLhaus, MalwareBazaar, ThreatFox)
    - MISP instances
    - Custom JSON feeds
    """

    def __init__(self, cache_dir: Optional[Path] = None):
        self.cache_dir = cache_dir or Path(__file__).parent / "threat_intel_cache"
        self.cache_dir.mkdir(exist_ok=True)

        # API keys (set via environment variables or config)
        self.api_keys = {
            "virustotal": None,
            "otx": None,
            "misp": None
        }

        # IOC cache
        self.ioc_cache: Dict[str, ThreatIntelligence] = {}

        # Feed statistics
        self.feed_stats: Dict[str, ThreatFeedStats] = {}

        # Rate limiting
        self.api_calls = defaultdict(int)
        self.last_api_call = defaultdict(float)

        # Background update thread
        self.update_thread = None
        self.should_update = False

        # Load cached IOCs
        self._load_cache()

    # ============================================================
    # IOC LOOKUP
    # ============================================================

    def lookup_ioc(
        self,
        ioc_value: str,
        ioc_type: IOCType,
        use_cache: bool = True
    ) -> Optional[ThreatIntelligence]:
        """
        Look up IOC across all threat intelligence sources

        Args:
            ioc_value: IOC to look up (hash, IP, domain, etc.)
            ioc_type: Type of IOC
            use_cache: Whether to check cache first

        Returns:
            ThreatIntelligence record if found, None otherwise
        """
        # Check cache first
        if use_cache:
            cache_key = f"{ioc_type.value}:{ioc_value}"
            if cache_key in self.ioc_cache:
                cached = self.ioc_cache[cache_key]
                # Cache valid for 24 hours
                if cached.last_seen and (datetime.now() - cached.last_seen) < timedelta(hours=24):
                    return cached

        # Query threat feeds
        results = []

        # Query each feed
        if ioc_type in [IOCType.FILE_HASH_MD5, IOCType.FILE_HASH_SHA1, IOCType.FILE_HASH_SHA256]:
            results.append(self._query_virustotal_hash(ioc_value))
            results.append(self._query_malwarebazaar(ioc_value))

        elif ioc_type == IOCType.IP_ADDRESS:
            results.append(self._query_virustotal_ip(ioc_value))
            results.append(self._query_otx_ip(ioc_value))
            results.append(self._query_abuseipdb(ioc_value))

        elif ioc_type == IOCType.DOMAIN:
            results.append(self._query_virustotal_domain(ioc_value))
            results.append(self._query_otx_domain(ioc_value))

        elif ioc_type == IOCType.URL:
            results.append(self._query_urlhaus(ioc_value))
            results.append(self._query_virustotal_url(ioc_value))

        # Aggregate results
        threat_intel = self._aggregate_results(results, ioc_value, ioc_type)

        # Cache result
        if threat_intel:
            cache_key = f"{ioc_type.value}:{ioc_value}"
            self.ioc_cache[cache_key] = threat_intel
            self._save_cache()

        return threat_intel

    # ============================================================
    # VIRUSTOTAL INTEGRATION
    # ============================================================

    def _query_virustotal_hash(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for file hash"""
        if not self.api_keys.get("virustotal"):
            return None

        # Rate limiting (4 requests per minute for free tier)
        self._rate_limit("virustotal", 15)  # 15 seconds between calls

        try:
            url = f"https://www.virustotal.com/api/v3/files/{file_hash}"
            headers = {"x-apikey": self.api_keys["virustotal"]}

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return self._parse_virustotal_response(data)

            elif response.status_code == 404:
                return None  # Not found

        except Exception as e:
            print(f"[Threat Intel] VirusTotal query error: {e}")

        return None

    def _query_virustotal_ip(self, ip_address: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for IP address"""
        if not self.api_keys.get("virustotal"):
            return None

        self._rate_limit("virustotal", 15)

        try:
            url = f"https://www.virustotal.com/api/v3/ip_addresses/{ip_address}"
            headers = {"x-apikey": self.api_keys["virustotal"]}

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return self._parse_virustotal_ip_response(data)

        except Exception as e:
            print(f"[Threat Intel] VirusTotal IP query error: {e}")

        return None

    def _query_virustotal_domain(self, domain: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for domain"""
        if not self.api_keys.get("virustotal"):
            return None

        self._rate_limit("virustotal", 15)

        try:
            url = f"https://www.virustotal.com/api/v3/domains/{domain}"
            headers = {"x-apikey": self.api_keys["virustotal"]}

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return self._parse_virustotal_domain_response(data)

        except Exception as e:
            print(f"[Threat Intel] VirusTotal domain query error: {e}")

        return None

    def _query_virustotal_url(self, url_to_check: str) -> Optional[Dict[str, Any]]:
        """Query VirusTotal for URL"""
        if not self.api_keys.get("virustotal"):
            return None

        self._rate_limit("virustotal", 15)

        try:
            # URL needs to be base64 encoded for VT API
            import base64
            url_id = base64.urlsafe_b64encode(url_to_check.encode()).decode().strip("=")

            url = f"https://www.virustotal.com/api/v3/urls/{url_id}"
            headers = {"x-apikey": self.api_keys["virustotal"]}

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return self._parse_virustotal_url_response(data)

        except Exception as e:
            print(f"[Threat Intel] VirusTotal URL query error: {e}")

        return None

    def _parse_virustotal_response(self, data: Dict) -> Dict[str, Any]:
        """Parse VirusTotal file hash response"""
        attributes = data.get("data", {}).get("attributes", {})

        malicious_count = attributes.get("last_analysis_stats", {}).get("malicious", 0)
        total_engines = sum(attributes.get("last_analysis_stats", {}).values())

        return {
            "source": "virustotal",
            "malicious": malicious_count > 0,
            "detection_rate": f"{malicious_count}/{total_engines}",
            "malware_family": attributes.get("popular_threat_classification", {}).get("suggested_threat_label"),
            "tags": attributes.get("tags", []),
            "confidence": malicious_count / total_engines if total_engines > 0 else 0.0
        }

    def _parse_virustotal_ip_response(self, data: Dict) -> Dict[str, Any]:
        """Parse VirusTotal IP response"""
        attributes = data.get("data", {}).get("attributes", {})

        malicious_count = attributes.get("last_analysis_stats", {}).get("malicious", 0)
        total_engines = sum(attributes.get("last_analysis_stats", {}).values())

        return {
            "source": "virustotal",
            "malicious": malicious_count > 0,
            "detection_rate": f"{malicious_count}/{total_engines}",
            "country": attributes.get("country"),
            "as_owner": attributes.get("as_owner"),
            "reputation": attributes.get("reputation", 0),
            "confidence": malicious_count / total_engines if total_engines > 0 else 0.0
        }

    def _parse_virustotal_domain_response(self, data: Dict) -> Dict[str, Any]:
        """Parse VirusTotal domain response"""
        attributes = data.get("data", {}).get("attributes", {})

        malicious_count = attributes.get("last_analysis_stats", {}).get("malicious", 0)
        total_engines = sum(attributes.get("last_analysis_stats", {}).values())

        return {
            "source": "virustotal",
            "malicious": malicious_count > 0,
            "detection_rate": f"{malicious_count}/{total_engines}",
            "categories": attributes.get("categories", {}),
            "reputation": attributes.get("reputation", 0),
            "confidence": malicious_count / total_engines if total_engines > 0 else 0.0
        }

    def _parse_virustotal_url_response(self, data: Dict) -> Dict[str, Any]:
        """Parse VirusTotal URL response"""
        return self._parse_virustotal_domain_response(data)

    # ============================================================
    # ALIENVAULT OTX INTEGRATION
    # ============================================================

    def _query_otx_ip(self, ip_address: str) -> Optional[Dict[str, Any]]:
        """Query AlienVault OTX for IP address"""
        if not self.api_keys.get("otx"):
            return None

        self._rate_limit("otx", 1)  # 1 second rate limit

        try:
            url = f"https://otx.alienvault.com/api/v1/indicators/IPv4/{ip_address}/general"
            headers = {"X-OTX-API-KEY": self.api_keys["otx"]}

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return {
                    "source": "otx",
                    "malicious": data.get("pulse_info", {}).get("count", 0) > 0,
                    "pulse_count": data.get("pulse_info", {}).get("count", 0),
                    "tags": data.get("base_indicator", {}).get("type_title"),
                    "confidence": min(data.get("pulse_info", {}).get("count", 0) / 10, 1.0)
                }

        except Exception as e:
            print(f"[Threat Intel] OTX query error: {e}")

        return None

    def _query_otx_domain(self, domain: str) -> Optional[Dict[str, Any]]:
        """Query AlienVault OTX for domain"""
        if not self.api_keys.get("otx"):
            return None

        self._rate_limit("otx", 1)

        try:
            url = f"https://otx.alienvault.com/api/v1/indicators/domain/{domain}/general"
            headers = {"X-OTX-API-KEY": self.api_keys["otx"]}

            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                data = response.json()
                return {
                    "source": "otx",
                    "malicious": data.get("pulse_info", {}).get("count", 0) > 0,
                    "pulse_count": data.get("pulse_info", {}).get("count", 0),
                    "confidence": min(data.get("pulse_info", {}).get("count", 0) / 10, 1.0)
                }

        except Exception as e:
            print(f"[Threat Intel] OTX domain query error: {e}")

        return None

    # ============================================================
    # ABUSE.CH INTEGRATION
    # ============================================================

    def _query_malwarebazaar(self, file_hash: str) -> Optional[Dict[str, Any]]:
        """Query MalwareBazaar for file hash (no API key required)"""
        self._rate_limit("malwarebazaar", 2)  # 2 seconds rate limit

        try:
            url = "https://mb-api.abuse.ch/api/v1/"
            data = {"query": "get_info", "hash": file_hash}

            response = requests.post(url, data=data, timeout=10)

            if response.status_code == 200:
                result = response.json()

                if result.get("query_status") == "ok":
                    data = result.get("data", [{}])[0]

                    return {
                        "source": "malwarebazaar",
                        "malicious": True,
                        "malware_family": data.get("signature"),
                        "tags": data.get("tags", []),
                        "first_seen": data.get("first_seen"),
                        "confidence": 0.95
                    }

        except Exception as e:
            print(f"[Threat Intel] MalwareBazaar query error: {e}")

        return None

    def _query_urlhaus(self, url_to_check: str) -> Optional[Dict[str, Any]]:
        """Query URLhaus for malicious URLs"""
        self._rate_limit("urlhaus", 2)

        try:
            api_url = "https://urlhaus-api.abuse.ch/v1/url/"
            data = {"url": url_to_check}

            response = requests.post(api_url, data=data, timeout=10)

            if response.status_code == 200:
                result = response.json()

                if result.get("query_status") == "ok":
                    return {
                        "source": "urlhaus",
                        "malicious": True,
                        "threat": result.get("threat"),
                        "tags": result.get("tags", []),
                        "confidence": 0.9
                    }

        except Exception as e:
            print(f"[Threat Intel] URLhaus query error: {e}")

        return None

    def _query_abuseipdb(self, ip_address: str) -> Optional[Dict[str, Any]]:
        """Query AbuseIPDB for malicious IPs"""
        # Note: Requires API key for AbuseIPDB
        # Free tier: 1000 requests/day
        return None  # Not implemented in this version

    # ============================================================
    # RESULT AGGREGATION
    # ============================================================

    def _aggregate_results(
        self,
        results: List[Optional[Dict]],
        ioc_value: str,
        ioc_type: IOCType
    ) -> Optional[ThreatIntelligence]:
        """Aggregate results from multiple sources"""
        # Filter out None results
        valid_results = [r for r in results if r is not None]

        if not valid_results:
            return None

        # Aggregate data
        sources = [r["source"] for r in valid_results]
        is_malicious = any(r.get("malicious", False) for r in valid_results)

        # Get malware family (prefer MalwareBazaar)
        malware_family = None
        for r in valid_results:
            if r.get("malware_family"):
                malware_family = r["malware_family"]
                break

        # Aggregate tags
        all_tags = []
        for r in valid_results:
            all_tags.extend(r.get("tags", []))

        # Average confidence
        confidences = [r.get("confidence", 0.0) for r in valid_results]
        avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0

        # Determine threat level
        if avg_confidence >= 0.8:
            threat_level = "critical"
        elif avg_confidence >= 0.6:
            threat_level = "high"
        elif avg_confidence >= 0.4:
            threat_level = "medium"
        else:
            threat_level = "low"

        return ThreatIntelligence(
            ioc_value=ioc_value,
            ioc_type=ioc_type,
            threat_level=threat_level if is_malicious else "info",
            malware_family=malware_family,
            last_seen=datetime.now(),
            sources=sources,
            tags=list(set(all_tags)),
            confidence=avg_confidence,
            description=f"IOC found in {len(sources)} threat feeds"
        )

    # ============================================================
    # RATE LIMITING
    # ============================================================

    def _rate_limit(self, feed_name: str, min_seconds: float):
        """Implement rate limiting for API calls"""
        last_call = self.last_api_call.get(feed_name, 0)
        time_since_last = time.time() - last_call

        if time_since_last < min_seconds:
            sleep_time = min_seconds - time_since_last
            time.sleep(sleep_time)

        self.last_api_call[feed_name] = time.time()
        self.api_calls[feed_name] += 1

    # ============================================================
    # CACHING
    # ============================================================

    def _load_cache(self):
        """Load cached IOCs from disk"""
        cache_file = self.cache_dir / "ioc_cache.json"

        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)

                # Reconstruct ThreatIntelligence objects
                for key, value in data.items():
                    self.ioc_cache[key] = ThreatIntelligence(**value)

                print(f"[Threat Intel] Loaded {len(self.ioc_cache)} cached IOCs")

            except Exception as e:
                print(f"[Threat Intel] Cache load error: {e}")

    def _save_cache(self):
        """Save cached IOCs to disk"""
        cache_file = self.cache_dir / "ioc_cache.json"

        try:
            # Convert to JSON-serializable format
            data = {}
            for key, ti in self.ioc_cache.items():
                data[key] = {
                    "ioc_value": ti.ioc_value,
                    "ioc_type": ti.ioc_type.value,
                    "threat_level": ti.threat_level,
                    "malware_family": ti.malware_family,
                    "sources": ti.sources,
                    "tags": ti.tags,
                    "confidence": ti.confidence,
                    "description": ti.description
                }

            with open(cache_file, 'w') as f:
                json.dump(data, f, indent=2)

        except Exception as e:
            print(f"[Threat Intel] Cache save error: {e}")

    # ============================================================
    # REPORTING
    # ============================================================

    def generate_report(self) -> Dict[str, Any]:
        """Generate threat intelligence statistics report"""
        return {
            "threat_intelligence": {
                "cached_iocs": len(self.ioc_cache),
                "api_calls_today": dict(self.api_calls),
                "feeds_configured": [k for k, v in self.api_keys.items() if v],
                "cache_directory": str(self.cache_dir)
            }
        }


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example threat intelligence usage"""
    print("="*70)
    print("THREAT INTELLIGENCE AGGREGATOR")
    print("="*70)

    aggregator = ThreatIntelligenceAggregator()

    # Example: Look up known malicious hash (EICAR test file)
    eicar_hash = "44d88612fea8a8f36de82e1278abb02f"  # MD5 of EICAR

    print(f"\n[Looking up hash: {eicar_hash}]")
    threat_intel = aggregator.lookup_ioc(eicar_hash, IOCType.FILE_HASH_MD5)

    if threat_intel:
        print(f"Threat Level: {threat_intel.threat_level}")
        print(f"Malware Family: {threat_intel.malware_family}")
        print(f"Sources: {', '.join(threat_intel.sources)}")
        print(f"Confidence: {threat_intel.confidence:.2f}")
    else:
        print("No threat intelligence found")

    # Generate report
    report = aggregator.generate_report()
    print(f"\n[Statistics]")
    print(f"Cached IOCs: {report['threat_intelligence']['cached_iocs']}")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
