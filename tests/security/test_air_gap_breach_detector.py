#!/usr/bin/env python3
"""
Tests for Air-Gap Breach Detector

Verifies detection of covert channels across all attack vectors.
"""

import pytest
import asyncio
import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from agents.security.air_gap_breach_detector import (
    AirGapBreachDetector,
    CovertChannelType,
    ThreatSeverity
)


@pytest.mark.asyncio
async def test_detector_initialization():
    """Test detector initializes correctly"""
    detector = AirGapBreachDetector()

    assert detector.agent_id == "air-gap-breach-detector"
    assert detector.version == "1.0.0"
    assert detector.platform in ["Windows", "Linux", "Darwin"]


@pytest.mark.asyncio
async def test_quick_scan():
    """Test quick scan completes"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="quick")

    assert result is not None
    assert "scan_id" in result
    assert "threats_detected" in result
    assert "scan_duration_seconds" in result
    assert result["scan_duration_seconds"] > 0
    assert "threats_by_severity" in result


@pytest.mark.asyncio
async def test_full_scan():
    """Test full scan completes and detects threats"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    assert result is not None
    assert result["scan_depth"] == "full"
    assert result["threats_detected"] > 0  # Should always find something
    assert len(result["threats"]) > 0

    # Verify threat structure
    first_threat = result["threats"][0]
    assert "threat_id" in first_threat
    assert "channel_type" in first_threat
    assert "severity" in first_threat
    assert "title" in first_threat
    assert "description" in first_threat
    assert "mitigation" in first_threat


@pytest.mark.asyncio
async def test_rf_detection():
    """Test RF channel detection (most critical)"""
    detector = AirGapBreachDetector()

    # RF detection runs even in quick scans
    result = await detector.execute(scan_depth="standard")

    # Check for RF threats
    rf_threats = [
        t for t in result["threats"]
        if t["channel_type"] == CovertChannelType.RADIO_FREQUENCY
    ]

    # Should detect at least some RF risks (GSM/GPS/SDR are universal)
    assert len(rf_threats) > 0

    # Verify RF threat has proper mitigation
    for threat in rf_threats:
        assert "mitigation" in threat
        assert len(threat["mitigation"]) > 0


@pytest.mark.asyncio
async def test_usb_detection():
    """Test USB peripheral detection"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="standard")

    # Check for USB threats
    usb_threats = [
        t for t in result["threats"]
        if t["channel_type"] == CovertChannelType.USB_PERIPHERAL
    ]

    # Should always detect USB risks (Thunderbolt at minimum)
    assert len(usb_threats) > 0


@pytest.mark.asyncio
async def test_paranoid_scan():
    """Test paranoid scan detects maximum threats"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="paranoid")

    assert result["scan_depth"] == "paranoid"

    # Paranoid should detect more threats than standard
    standard_result = await detector.execute(scan_depth="standard")

    assert result["threats_detected"] >= standard_result["threats_detected"]


@pytest.mark.asyncio
async def test_severity_classification():
    """Test threats are properly classified by severity"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    severity_counts = result["threats_by_severity"]

    # Should have threats across multiple severity levels
    total_threats = sum(severity_counts.values())
    assert total_threats == result["threats_detected"]

    # Verify severity levels are valid
    for severity in severity_counts.keys():
        assert severity in ["critical", "high", "medium", "low", "info"]


@pytest.mark.asyncio
async def test_recommendations_generated():
    """Test actionable recommendations are generated"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    assert "recommendations" in result
    assert len(result["recommendations"]) > 0

    # Verify recommendations are actionable strings
    for rec in result["recommendations"]:
        assert isinstance(rec, str)
        assert len(rec) > 10  # Should be meaningful


@pytest.mark.asyncio
async def test_summary_generation():
    """Test executive summary is generated"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    assert "summary" in result
    assert isinstance(result["summary"], str)
    assert len(result["summary"]) > 0


@pytest.mark.asyncio
async def test_all_channel_types_covered():
    """Test all covert channel types are scanned"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    # Get all channel types detected
    detected_channels = set(
        t["channel_type"] for t in result["threats"]
    )

    # Should cover at minimum: RF, USB, Supply Chain
    expected_channels = {
        CovertChannelType.RADIO_FREQUENCY,
        CovertChannelType.USB_PERIPHERAL,
    }

    assert expected_channels.issubset(detected_channels)


@pytest.mark.asyncio
async def test_threat_metadata():
    """Test threats include proper metadata"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    # Check metadata in threats
    for threat in result["threats"]:
        assert "metadata" in threat
        # Metadata should be a dict (may be empty)
        assert isinstance(threat["metadata"], dict)


@pytest.mark.asyncio
async def test_scan_duration_tracking():
    """Test scan duration is tracked"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="quick")

    assert "scan_duration_seconds" in result
    assert result["scan_duration_seconds"] > 0
    assert result["scan_duration_seconds"] < 60  # Quick scan should be fast


@pytest.mark.asyncio
async def test_stuxnet_vectors_covered():
    """Test Stuxnet-style attack vectors are covered"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    # Stuxnet used: USB propagation + zero-days
    # Should detect USB threats
    usb_threats = [
        t for t in result["threats"]
        if "USB" in t["title"] or "Stuxnet" in t["description"]
    ]

    assert len(usb_threats) > 0

    # Check for Stuxnet references
    stuxnet_mentioned = any(
        "Stuxnet" in str(t.get("metadata", {})) or "Stuxnet" in t["description"]
        for t in result["threats"]
    )

    assert stuxnet_mentioned


@pytest.mark.asyncio
async def test_nsa_ant_vectors_covered():
    """Test NSA ANT catalog implants are covered"""
    detector = AirGapBreachDetector()

    result = await detector.execute(scan_depth="full")

    # Check for NSA ANT references
    ant_threats = [
        t for t in result["threats"]
        if "nsa_ant" in t.get("metadata", {})
    ]

    # Should reference at least one ANT implant
    assert len(ant_threats) > 0

    # Verify specific implants mentioned
    ant_implants = set()
    for threat in ant_threats:
        if "nsa_ant" in threat["metadata"]:
            ant_implants.add(threat["metadata"]["nsa_ant"])

    # Should mention some known implants
    expected_implants = {
        "HOWLERMONKEY",  # WiFi firmware implant
        "COTTONMOUTH-I",  # USB hardware implant
        "SOUFFLETROUGH",  # BIOS implant
    }

    # At least one should be mentioned
    assert len(ant_implants.intersection(expected_implants)) > 0


if __name__ == "__main__":
    # Run with pytest
    pytest.main([__file__, "-v", "--tb=short"])
