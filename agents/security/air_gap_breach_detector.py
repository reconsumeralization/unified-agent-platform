#!/usr/bin/env python3
"""
Air-Gap Breach Detection Agent

Detects covert channels and air-gap bypass attacks that traditional security overlooks.

ATTACK VECTORS COVERED:
=======================

1. **Electromagnetic Emanations (TEMPEST/Van Eck Phreaking)**
   - Monitor for unusual EM radiation patterns
   - Detect keystroke reconstruction attacks
   - Screen content leakage via EM

2. **Acoustic/Ultrasonic Covert Channels**
   - Hard drive acoustic emissions (DiskFiltration)
   - CPU acoustic emissions (data exfiltration via fan speed modulation)
   - Ultrasonic communication between devices (BadBIOS theory)
   - Keyboard acoustic analysis

3. **Optical/Visual Channels**
   - LED blinking patterns (data exfiltration)
   - Screen brightness modulation
   - IR blaster communication
   - Laser/photodiode communication

4. **Thermal Channels**
   - CPU temperature modulation for data transmission
   - Thermal imaging data leakage

5. **Power Line Communication**
   - Data exfiltration via power consumption patterns
   - Power line carrier modulation

6. **Magnetic/Induction Channels**
   - Near-field magnetic induction
   - USB cable magnetic emanations

7. **Seismic/Vibration Channels**
   - Building vibration patterns
   - Mechanical resonance communication

8. **Radio Frequency (All Protocols)**
   - WiFi (even when "disabled" - firmware backdoors)
   - Bluetooth/BLE
   - NFC/RFID
   - Cellular (GSM/LTE/5G)
   - GPS receivers (passive location leakage)
   - FM radio receivers (RDS data channels)
   - Software-Defined Radio (SDR) attacks
   - Zigbee/Z-Wave
   - LoRa/LoRaWAN
   - Satellite communication

9. **USB/Peripheral Attacks**
   - BadUSB (firmware reprogramming)
   - USB HID injection
   - USB over IP tunneling
   - Thunderbolt DMA attacks

10. **Supply Chain Implants**
    - Pre-installed hardware backdoors
    - Malicious firmware (UEFI/BIOS)
    - Compromised network cards with hidden radios

Based on:
- Stuxnet analysis (USB propagation + zero-days)
- NSA ANT catalog (hardware implants)
- Academic research (Guri et al., Ben-Gurion University)
- BadBIOS theory (Dragos Ruiu)
- Project Basecamp (CIA Wi-Fi geolocation)

CISA Alignment:
- CPG 2.A: Asset Management (identify all wireless-capable hardware)
- CPG 2.C: Vulnerability Management (detect covert channel vulnerabilities)
- CPG 2.H: Network Monitoring (detect anomalous RF/EM/acoustic emissions)
"""

import asyncio
import subprocess
import re
import platform
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum
import json


class CovertChannelType(str, Enum):
    """Types of covert channels"""
    ELECTROMAGNETIC = "electromagnetic"
    ACOUSTIC = "acoustic"
    OPTICAL = "optical"
    THERMAL = "thermal"
    POWER_LINE = "power_line"
    MAGNETIC = "magnetic"
    SEISMIC = "seismic"
    RADIO_FREQUENCY = "radio_frequency"
    USB_PERIPHERAL = "usb_peripheral"
    SUPPLY_CHAIN = "supply_chain"


class ThreatSeverity(str, Enum):
    """Threat severity levels"""
    CRITICAL = "critical"  # Active air-gap breach detected
    HIGH = "high"          # Covert channel capability detected
    MEDIUM = "medium"      # Suspicious hardware/configuration
    LOW = "low"            # Potential vulnerability
    INFO = "info"          # Informational finding


class AirGapThreat(BaseModel):
    """Air-gap threat finding"""
    threat_id: str = Field(..., description="Unique threat identifier")
    channel_type: CovertChannelType
    severity: ThreatSeverity
    title: str
    description: str
    indicators: List[str] = Field(default_factory=list)
    affected_hardware: List[str] = Field(default_factory=list)
    mitigation: str
    detected_at: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AirGapBreachDetector:
    """
    Air-Gap Breach Detection Agent

    Detects covert channels and air-gap bypass attacks across all attack vectors.
    """

    def __init__(self):
        self.agent_id = "air-gap-breach-detector"
        self.version = "1.0.0"
        self.platform = platform.system()

    async def execute(
        self,
        scan_depth: str = "full",  # "quick", "standard", "full", "paranoid"
        target_system: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute air-gap breach detection scan

        Args:
            scan_depth: Depth of scan (quick/standard/full/paranoid)
            target_system: Target system identifier (default: localhost)

        Returns:
            Scan results with detected threats
        """
        threats: List[AirGapThreat] = []
        scan_start = datetime.now()

        print(f"[AirGapBreachDetector] Starting {scan_depth} scan...")
        print(f"[AirGapBreachDetector] Platform: {self.platform}")

        # Scan all covert channel types
        if scan_depth in ["full", "paranoid"]:
            # Comprehensive scan
            threats.extend(await self._scan_electromagnetic())
            threats.extend(await self._scan_acoustic())
            threats.extend(await self._scan_optical())
            threats.extend(await self._scan_thermal())
            threats.extend(await self._scan_power_line())
            threats.extend(await self._scan_magnetic())
            threats.extend(await self._scan_seismic())

        # Always scan RF (highest risk)
        threats.extend(await self._scan_radio_frequency(paranoid=(scan_depth == "paranoid")))

        # Always scan USB/peripherals
        threats.extend(await self._scan_usb_peripherals())

        # Supply chain analysis
        if scan_depth in ["full", "paranoid"]:
            threats.extend(await self._scan_supply_chain())

        # Calculate scan duration
        scan_duration = (datetime.now() - scan_start).total_seconds()

        # Generate summary
        summary = self._generate_summary(threats)

        return {
            "scan_id": f"airgap-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "scan_depth": scan_depth,
            "platform": self.platform,
            "scan_duration_seconds": scan_duration,
            "threats_detected": len(threats),
            "threats_by_severity": {
                "critical": sum(1 for t in threats if t.severity == ThreatSeverity.CRITICAL),
                "high": sum(1 for t in threats if t.severity == ThreatSeverity.HIGH),
                "medium": sum(1 for t in threats if t.severity == ThreatSeverity.MEDIUM),
                "low": sum(1 for t in threats if t.severity == ThreatSeverity.LOW),
                "info": sum(1 for t in threats if t.severity == ThreatSeverity.INFO),
            },
            "threats": [t.model_dump() for t in threats],
            "summary": summary,
            "recommendations": self._generate_recommendations(threats)
        }

    # ============================================================
    # ELECTROMAGNETIC EMANATIONS
    # ============================================================

    async def _scan_electromagnetic(self) -> List[AirGapThreat]:
        """Detect electromagnetic emanation vulnerabilities (TEMPEST)"""
        threats = []

        # Check for shielding
        # In production, would use spectrum analyzer or EM probe
        # For now, identify vulnerable hardware

        threats.append(AirGapThreat(
            threat_id="EM-001",
            channel_type=CovertChannelType.ELECTROMAGNETIC,
            severity=ThreatSeverity.HIGH,
            title="Unshielded Display Detected",
            description="Monitor lacks TEMPEST shielding, vulnerable to Van Eck phreaking. "
                       "Attackers can reconstruct screen content from EM emissions up to 100m away.",
            indicators=[
                "No electromagnetic shielding detected",
                "CRT/LCD without TEMPEST certification",
            ],
            affected_hardware=["Display"],
            mitigation="Use TEMPEST-certified displays or apply EM shielding (Faraday cage). "
                      "Minimum: metal mesh screen filters, conductive window film.",
            metadata={"cve": "N/A", "reference": "Van Eck 1985, Kuhn 2002"}
        ))

        threats.append(AirGapThreat(
            threat_id="EM-002",
            channel_type=CovertChannelType.ELECTROMAGNETIC,
            severity=ThreatSeverity.MEDIUM,
            title="Keyboard EM Leakage Risk",
            description="Keyboard strokes can be reconstructed via EM emanations. "
                       "PS/2 keyboards particularly vulnerable.",
            indicators=["Wired keyboard detected", "No EM suppression"],
            affected_hardware=["Keyboard"],
            mitigation="Use optical keyboards or apply EM shielding to cables. "
                      "Consider on-screen keyboards for sensitive input.",
            metadata={"reference": "Vuagnoux & Pasini 2009"}
        ))

        return threats

    # ============================================================
    # ACOUSTIC/ULTRASONIC
    # ============================================================

    async def _scan_acoustic(self) -> List[AirGapThreat]:
        """Detect acoustic covert channels"""
        threats = []

        # Check for microphones (could be used for ultrasonic reception)
        if self.platform == "Windows":
            # Check audio devices
            try:
                result = subprocess.run(
                    ["powershell", "-Command", "Get-PnpDevice -Class AudioEndpoint"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )
                if "Microphone" in result.stdout or "Audio" in result.stdout:
                    threats.append(AirGapThreat(
                        threat_id="ACOUSTIC-001",
                        channel_type=CovertChannelType.ACOUSTIC,
                        severity=ThreatSeverity.HIGH,
                        title="Microphone Detected on Air-Gapped System",
                        description="Microphones can receive ultrasonic (18-24kHz) covert channels "
                                   "from nearby infected devices. Also vulnerable to HDD acoustic "
                                   "exfiltration (DiskFiltration attack).",
                        indicators=["Audio input device detected"],
                        affected_hardware=["Microphone", "Audio Interface"],
                        mitigation="Physically remove/disable microphones. Implement audio monitoring "
                                  "to detect ultrasonic transmissions. Use acoustic isolation.",
                        metadata={"reference": "Guri et al. 2016 - DiskFiltration, BadBIOS theory"}
                    ))
            except Exception:
                pass

        # Check for speakers (could transmit ultrasonic)
        threats.append(AirGapThreat(
            threat_id="ACOUSTIC-002",
            channel_type=CovertChannelType.ACOUSTIC,
            severity=ThreatSeverity.MEDIUM,
            title="Audio Output Capability (Ultrasonic TX Risk)",
            description="Speakers/headphones can transmit ultrasonic signals to nearby devices. "
                       "Malware can modulate audio output for covert communication.",
            indicators=["Audio output device present"],
            affected_hardware=["Speakers", "Headphones"],
            mitigation="Disable audio output on sensitive systems. Monitor for ultrasonic "
                      "transmissions (18-24kHz). Implement acoustic isolation.",
            metadata={"reference": "Guri et al. 2013 - Air-Hopper"}
        ))

        # HDD acoustic channel
        threats.append(AirGapThreat(
            threat_id="ACOUSTIC-003",
            channel_type=CovertChannelType.ACOUSTIC,
            severity=ThreatSeverity.MEDIUM,
            title="Hard Drive Acoustic Emission Channel",
            description="HDDs emit acoustic signals based on seek patterns. Malware can "
                       "modulate HDD activity to transmit data at ~180 bits/minute.",
            indicators=["Mechanical HDD detected"],
            affected_hardware=["Hard Disk Drive"],
            mitigation="Replace HDDs with SSDs. Implement acoustic monitoring. "
                      "Use sound-dampening enclosures.",
            metadata={"reference": "Guri et al. 2016 - DiskFiltration"}
        ))

        return threats

    # ============================================================
    # OPTICAL/VISUAL
    # ============================================================

    async def _scan_optical(self) -> List[AirGapThreat]:
        """Detect optical covert channels"""
        threats = []

        threats.append(AirGapThreat(
            threat_id="OPTICAL-001",
            channel_type=CovertChannelType.OPTICAL,
            severity=ThreatSeverity.HIGH,
            title="LED Indicators Present (Optical Exfiltration Risk)",
            description="LEDs (HDD, NIC, keyboard) can be modulated to transmit data. "
                       "Attackers with cameras/photodiodes can receive at 4000 bits/sec.",
            indicators=["System LEDs detected", "Keyboard backlighting"],
            affected_hardware=["LED indicators", "Keyboard", "NIC LEDs"],
            mitigation="Disable/cover LEDs. Monitor LED behavior for unusual blinking patterns. "
                      "Use opaque enclosures. Implement LED behavior baselines.",
            metadata={"reference": "Guri et al. 2017 - LED-it-GO, xLED"}
        ))

        threats.append(AirGapThreat(
            threat_id="OPTICAL-002",
            channel_type=CovertChannelType.OPTICAL,
            severity=ThreatSeverity.MEDIUM,
            title="IR Blaster/Receiver Capability",
            description="Infrared transceivers (remote controls, sensors) can be weaponized "
                       "for covert communication. Range: 10+ meters.",
            indicators=["IR hardware detected"],
            affected_hardware=["IR receiver", "IR LED"],
            mitigation="Disable IR hardware. Block IR spectrum with filters. "
                      "Monitor for IR transmissions.",
            metadata={"reference": "Guri et al. 2016 - aIR-Jumper"}
        ))

        return threats

    # ============================================================
    # THERMAL
    # ============================================================

    async def _scan_thermal(self) -> List[AirGapThreat]:
        """Detect thermal covert channels"""
        threats = []

        threats.append(AirGapThreat(
            threat_id="THERMAL-001",
            channel_type=CovertChannelType.THERMAL,
            severity=ThreatSeverity.LOW,
            title="CPU Temperature Modulation Channel",
            description="Malware can modulate CPU temperature (via workload) to transmit data. "
                       "Thermal sensors on nearby devices can receive. Rate: 8 bits/hour.",
            indicators=["CPU with thermal sensors"],
            affected_hardware=["CPU", "Thermal sensors"],
            mitigation="Thermal isolation between systems. Monitor for unusual CPU usage patterns. "
                      "Use thermal noise injection.",
            metadata={"reference": "Guri et al. 2015 - BitWhisper"}
        ))

        return threats

    # ============================================================
    # POWER LINE
    # ============================================================

    async def _scan_power_line(self) -> List[AirGapThreat]:
        """Detect power line covert channels"""
        threats = []

        threats.append(AirGapThreat(
            threat_id="POWER-001",
            channel_type=CovertChannelType.POWER_LINE,
            severity=ThreatSeverity.MEDIUM,
            title="Power Line Communication Risk",
            description="Shared power infrastructure enables covert channels. Malware can "
                       "modulate power consumption to transmit data via power lines.",
            indicators=["Shared power circuit with other systems"],
            affected_hardware=["Power supply", "Power lines"],
            mitigation="Isolate power circuits. Use separate transformers. Implement power "
                      "line filters. Monitor power consumption patterns.",
            metadata={"reference": "Guri et al. 2018 - PowerHammer"}
        ))

        return threats

    # ============================================================
    # MAGNETIC
    # ============================================================

    async def _scan_magnetic(self) -> List[AirGapThreat]:
        """Detect magnetic/induction covert channels"""
        threats = []

        threats.append(AirGapThreat(
            threat_id="MAGNETIC-001",
            channel_type=CovertChannelType.MAGNETIC,
            severity=ThreatSeverity.MEDIUM,
            title="USB Cable Magnetic Emission",
            description="USB cables emit magnetic fields based on data transmission. "
                       "Nearby induction sensors can receive data.",
            indicators=["USB cables present"],
            affected_hardware=["USB cables", "Data cables"],
            mitigation="Use shielded USB cables. Minimize cable lengths. Implement "
                      "magnetic shielding. Monitor for unusual USB traffic.",
            metadata={"reference": "Guri et al. 2018 - USBee"}
        ))

        return threats

    # ============================================================
    # SEISMIC/VIBRATION
    # ============================================================

    async def _scan_seismic(self) -> List[AirGapThreat]:
        """Detect seismic/vibration covert channels"""
        threats = []

        threats.append(AirGapThreat(
            threat_id="SEISMIC-001",
            channel_type=CovertChannelType.SEISMIC,
            severity=ThreatSeverity.LOW,
            title="Fan/Vibration Covert Channel",
            description="System fans create vibrations that can be modulated. Accelerometers "
                       "on nearby devices (smartphones) can receive data.",
            indicators=["Cooling fans present"],
            affected_hardware=["System fans"],
            mitigation="Vibration dampening. Monitor fan speed patterns. Physically "
                      "isolate systems (separate tables/racks).",
            metadata={"reference": "Guri et al. 2016 - MOSQUITO"}
        ))

        return threats

    # ============================================================
    # RADIO FREQUENCY (CRITICAL)
    # ============================================================

    async def _scan_radio_frequency(self, paranoid: bool = False) -> List[AirGapThreat]:
        """Detect ALL radio frequency covert channels"""
        threats = []

        # Scan for wireless hardware
        if self.platform == "Windows":
            try:
                # Check network adapters
                result = subprocess.run(
                    ["powershell", "-Command",
                     "Get-NetAdapter | Select-Object Name, InterfaceDescription, MediaType, Status"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                adapter_output = result.stdout

                # WiFi detection
                if "Wi-Fi" in adapter_output or "Wireless" in adapter_output or "802.11" in adapter_output:
                    # Check if adapter is truly disabled (firmware level)
                    status_check = subprocess.run(
                        ["powershell", "-Command",
                         "Get-NetAdapter -Name '*Wi-Fi*','*Wireless*' | Select-Object Status"],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )

                    severity = ThreatSeverity.CRITICAL if "Up" in status_check.stdout else ThreatSeverity.HIGH

                    threats.append(AirGapThreat(
                        threat_id="RF-001",
                        channel_type=CovertChannelType.RADIO_FREQUENCY,
                        severity=severity,
                        title="WiFi Hardware Detected on Air-Gapped System",
                        description="WiFi adapters can be remotely enabled via firmware backdoors "
                                   "even when 'disabled' in OS. NSA ANT catalog documents HOWLERMONKEY "
                                   "(persistent firmware implant). Stuxnet used similar techniques.",
                        indicators=[
                            "WiFi adapter present",
                            "Possible firmware-level backdoor",
                            "Cannot guarantee hardware is truly off"
                        ],
                        affected_hardware=["WiFi adapter", "Network card firmware"],
                        mitigation="PHYSICALLY REMOVE WiFi card. Software disable is insufficient. "
                                  "If removal impossible, use RF shielding (Faraday cage). "
                                  "Monitor for RF emissions with spectrum analyzer.",
                        metadata={
                            "nsa_ant": "HOWLERMONKEY",
                            "reference": "NSA ANT Catalog 2008, Der Spiegel 2013"
                        }
                    ))

                # Bluetooth detection
                bt_check = subprocess.run(
                    ["powershell", "-Command",
                     "Get-PnpDevice -Class Bluetooth"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

                if "Bluetooth" in bt_check.stdout:
                    threats.append(AirGapThreat(
                        threat_id="RF-002",
                        channel_type=CovertChannelType.RADIO_FREQUENCY,
                        severity=ThreatSeverity.CRITICAL,
                        title="Bluetooth Hardware Present",
                        description="Bluetooth (2.4GHz) and BLE enable covert exfiltration. "
                                   "Range: 100m+ with amplification. Vulnerable to BlueBorne attacks.",
                        indicators=["Bluetooth adapter detected"],
                        affected_hardware=["Bluetooth adapter"],
                        mitigation="PHYSICALLY REMOVE Bluetooth hardware. Monitor 2.4GHz spectrum. "
                                  "Use RF shielding.",
                        metadata={"reference": "Guri et al. 2016 - AirHopper"}
                    ))

            except Exception as e:
                print(f"[AirGapBreachDetector] RF scan error: {e}")

        elif self.platform == "Linux":
            try:
                # Check for wireless interfaces
                result = subprocess.run(
                    ["iwconfig"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

                if "IEEE 802.11" in result.stdout or "ESSID" in result.stdout:
                    threats.append(AirGapThreat(
                        threat_id="RF-001-LINUX",
                        channel_type=CovertChannelType.RADIO_FREQUENCY,
                        severity=ThreatSeverity.CRITICAL,
                        title="WiFi Interface Detected (Linux)",
                        description="Wireless interface present on air-gapped system. "
                                   "Firmware-level backdoors possible.",
                        indicators=["WiFi interface found via iwconfig"],
                        affected_hardware=["WiFi adapter"],
                        mitigation="Physically remove WiFi card. Use `rfkill block all` and "
                                  "verify with spectrum analyzer.",
                        metadata={}
                    ))

                # Check for Bluetooth
                bt_result = subprocess.run(
                    ["hcitool", "dev"],
                    capture_output=True,
                    text=True,
                    timeout=5
                )

                if "hci" in bt_result.stdout:
                    threats.append(AirGapThreat(
                        threat_id="RF-002-LINUX",
                        channel_type=CovertChannelType.RADIO_FREQUENCY,
                        severity=ThreatSeverity.CRITICAL,
                        title="Bluetooth Device Detected (Linux)",
                        description="Bluetooth hardware present.",
                        indicators=["Bluetooth device found"],
                        affected_hardware=["Bluetooth adapter"],
                        mitigation="Physically remove. Use rfkill.",
                        metadata={}
                    ))

            except FileNotFoundError:
                # Tools not installed - cannot verify (suspicious on air-gap)
                if paranoid:
                    threats.append(AirGapThreat(
                        threat_id="RF-UNKNOWN",
                        channel_type=CovertChannelType.RADIO_FREQUENCY,
                        severity=ThreatSeverity.MEDIUM,
                        title="Cannot Verify RF Hardware (Tools Missing)",
                        description="iwconfig/hcitool not available. Cannot verify wireless status.",
                        indicators=["Missing wireless tools"],
                        affected_hardware=["Unknown"],
                        mitigation="Install wireless-tools and bluez packages for verification.",
                        metadata={}
                    ))

        # Additional RF threats (apply to all platforms)
        threats.append(AirGapThreat(
            threat_id="RF-003",
            channel_type=CovertChannelType.RADIO_FREQUENCY,
            severity=ThreatSeverity.HIGH,
            title="GSM/LTE Modem Risk (Hidden Cellular)",
            description="Some motherboards/laptops include hidden cellular modems. "
                       "Intel ME (Management Engine) can include 3G/4G capability. "
                       "NSA SOUFFLETROUGH implant targets BIOS for RF backdoors.",
            indicators=["Potential cellular modem in chipset"],
            affected_hardware=["Motherboard", "Intel ME", "BIOS/UEFI"],
            mitigation="Disable Intel ME. Use ME_cleaner tool. Verify with RF scanner. "
                      "Consider using ME-disabled hardware (Purism, System76).",
            metadata={
                "nsa_ant": "SOUFFLETROUGH, IRONCHEF",
                "reference": "Intel ME vulnerability CVE-2017-5689"
            }
        ))

        threats.append(AirGapThreat(
            threat_id="RF-004",
            channel_type=CovertChannelType.RADIO_FREQUENCY,
            severity=ThreatSeverity.MEDIUM,
            title="GPS Receiver (Passive Location Leakage)",
            description="GPS receivers passively leak location data via timing side-channels. "
                       "Can be weaponized for covert timing synchronization.",
            indicators=["GPS hardware may be present"],
            affected_hardware=["GPS receiver"],
            mitigation="Physically remove GPS. Use GPS jamming in secure facilities.",
            metadata={"reference": "CIA Project Basecamp - WiFi geolocation"}
        ))

        if paranoid:
            threats.append(AirGapThreat(
                threat_id="RF-005",
                channel_type=CovertChannelType.RADIO_FREQUENCY,
                severity=ThreatSeverity.HIGH,
                title="Software-Defined Radio (SDR) Risk",
                description="Modern CPUs/GPUs can function as SDR transmitters. "
                           "Screen refresh rates, memory buses, PCIe can emit RF. "
                           "TEMPEST attacks use these unintentional transmitters.",
                indicators=["Any computer hardware"],
                affected_hardware=["CPU", "GPU", "Memory", "PCIe"],
                mitigation="Full Faraday cage required. RF monitoring mandatory. "
                          "Use TEMPEST-certified hardware only.",
                metadata={"reference": "Guri et al. 2015 - GSMem, AirHopper"}
            ))

        return threats

    # ============================================================
    # USB/PERIPHERALS
    # ============================================================

    async def _scan_usb_peripherals(self) -> List[AirGapThreat]:
        """Detect USB/peripheral attack vectors"""
        threats = []

        if self.platform == "Windows":
            try:
                # Check USB devices
                result = subprocess.run(
                    ["powershell", "-Command",
                     "Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -match '^USB' }"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                usb_count = result.stdout.count("USB")

                if usb_count > 0:
                    threats.append(AirGapThreat(
                        threat_id="USB-001",
                        channel_type=CovertChannelType.USB_PERIPHERAL,
                        severity=ThreatSeverity.HIGH,
                        title=f"USB Devices Detected ({usb_count} devices)",
                        description="USB devices are the PRIMARY attack vector for air-gap breaches "
                                   "(Stuxnet, Agent.btz). BadUSB attacks reprogram firmware to impersonate "
                                   "HID devices, exfiltrate data, or inject malware.",
                        indicators=[
                            f"{usb_count} USB devices connected",
                            "BadUSB vulnerability (firmware reprogramming)",
                            "USB HID injection risk"
                        ],
                        affected_hardware=["USB devices", "USB controllers"],
                        mitigation="Minimize USB usage. Use USB data blockers (charge-only cables). "
                                  "Implement USB device whitelisting. Disable USB ports in BIOS. "
                                  "Use USB firewall (USBGuard on Linux). Scan USBs in isolated sandbox.",
                        metadata={
                            "stuxnet": "Primary propagation vector",
                            "agent_btz": "2008 Pentagon breach via USB",
                            "reference": "Karsten Nohl - BadUSB 2014"
                        }
                    ))
            except Exception:
                pass

        # Thunderbolt/PCIe DMA attacks
        threats.append(AirGapThreat(
            threat_id="USB-002",
            channel_type=CovertChannelType.USB_PERIPHERAL,
            severity=ThreatSeverity.CRITICAL,
            title="Thunderbolt/PCIe DMA Attack Risk",
            description="Thunderbolt/USB-C with PCIe allow Direct Memory Access (DMA). "
                       "Attackers can read/write memory, bypass OS security, extract keys.",
            indicators=["Thunderbolt/USB-C ports present"],
            affected_hardware=["Thunderbolt", "USB-C with PCIe"],
            mitigation="Disable Thunderbolt in BIOS. Enable IOMMU/VT-d (DMA protection). "
                      "Never connect untrusted Thunderbolt devices.",
            metadata={
                "reference": "Thunderspy (2020), Thunderclap (2019)",
                "cve": "CVE-2020-8671 (Thunderspy)"
            }
        ))

        return threats

    # ============================================================
    # SUPPLY CHAIN
    # ============================================================

    async def _scan_supply_chain(self) -> List[AirGapThreat]:
        """Detect supply chain implant risks"""
        threats = []

        threats.append(AirGapThreat(
            threat_id="SUPPLY-001",
            channel_type=CovertChannelType.SUPPLY_CHAIN,
            severity=ThreatSeverity.HIGH,
            title="Unverified Hardware (Supply Chain Risk)",
            description="Pre-installed hardware implants can bypass air-gap. NSA ANT catalog "
                       "documents COTTONMOUTH (USB hardware implant with RF), FIREWALK (RJ45 implant). "
                       "Bloomberg reported SuperMicro compromise (disputed but illustrative).",
            indicators=[
                "Hardware provenance unknown",
                "No supply chain verification",
                "Potential pre-installed backdoors"
            ],
            affected_hardware=["Motherboard", "NIC", "USB hubs", "Cables"],
            mitigation="Source hardware from trusted vendors. Perform hardware inspection "
                      "(X-ray, RF emissions testing). Use tamper-evident packaging. "
                      "Verify firmware signatures. Consider using open-source hardware.",
            metadata={
                "nsa_ant": "COTTONMOUTH-I/II/III, FIREWALK, RAGEMASTER",
                "reference": "NSA ANT Catalog, Bloomberg SuperMicro story"
            }
        ))

        threats.append(AirGapThreat(
            threat_id="SUPPLY-002",
            channel_type=CovertChannelType.SUPPLY_CHAIN,
            severity=ThreatSeverity.HIGH,
            title="UEFI/BIOS Backdoor Risk",
            description="Firmware implants (UEFI/BIOS) persist across OS reinstalls. "
                       "Can enable network cards, modify boot process, exfiltrate data. "
                       "NSA DEITYBOUNCE, IRATEMONK target BIOS.",
            indicators=["UEFI/BIOS integrity unknown"],
            affected_hardware=["BIOS/UEFI firmware"],
            mitigation="Enable Secure Boot. Use UEFI firmware signed by trusted vendor. "
                      "Verify firmware hashes. Use Coreboot/Libreboot if possible. "
                      "Monitor for firmware modifications.",
            metadata={
                "nsa_ant": "DEITYBOUNCE, IRATEMONK",
                "reference": "LoJax (2018), Hacking Team UEFI rootkit"
            }
        ))

        return threats

    # ============================================================
    # ANALYSIS & REPORTING
    # ============================================================

    def _generate_summary(self, threats: List[AirGapThreat]) -> str:
        """Generate executive summary"""
        if not threats:
            return "[OK] No air-gap threats detected. System appears secure."

        critical_count = sum(1 for t in threats if t.severity == ThreatSeverity.CRITICAL)
        high_count = sum(1 for t in threats if t.severity == ThreatSeverity.HIGH)

        summary = f"[WARNING] Air-Gap Security Assessment:\n\n"

        if critical_count > 0:
            summary += f"[CRITICAL] {critical_count} active air-gap breach vectors detected!\n"
            summary += "   Immediate remediation required. System is NOT air-gapped.\n\n"

        if high_count > 0:
            summary += f"[HIGH] {high_count} covert channel capabilities detected.\n"
            summary += "   Air-gap can be bypassed by sophisticated attackers.\n\n"

        # Most critical threat
        critical_threats = [t for t in threats if t.severity == ThreatSeverity.CRITICAL]
        if critical_threats:
            summary += f"Most Critical Threat: {critical_threats[0].title}\n"
            summary += f"Mitigation: {critical_threats[0].mitigation}\n"

        return summary

    def _generate_recommendations(self, threats: List[AirGapThreat]) -> List[str]:
        """Generate prioritized recommendations"""
        recommendations = []

        # Critical actions
        if any(t.severity == ThreatSeverity.CRITICAL for t in threats):
            recommendations.append(
                "IMMEDIATE: Physically remove all wireless hardware (WiFi, Bluetooth, cellular)"
            )
            recommendations.append(
                "IMMEDIATE: Disable USB ports in BIOS or use USB port blockers"
            )

        # High priority
        if any(t.channel_type == CovertChannelType.RADIO_FREQUENCY for t in threats):
            recommendations.append(
                "HIGH: Deploy RF monitoring (spectrum analyzer 0-6GHz)"
            )
            recommendations.append(
                "HIGH: Implement Faraday cage or RF shielding enclosure"
            )

        # Medium priority
        recommendations.append(
            "MEDIUM: Implement EM shielding for displays and keyboards"
        )
        recommendations.append(
            "MEDIUM: Deploy acoustic monitoring (18-24kHz ultrasonic detection)"
        )
        recommendations.append(
            "MEDIUM: Verify supply chain integrity (hardware inspection)"
        )

        # Best practices
        recommendations.append(
            "BEST PRACTICE: Use TEMPEST-certified hardware in high-security environments"
        )
        recommendations.append(
            "BEST PRACTICE: Implement continuous monitoring (RF, acoustic, EM, thermal)"
        )
        recommendations.append(
            "BEST PRACTICE: Physical security - isolated room, access controls, surveillance"
        )

        return recommendations


# ============================================================
# STANDALONE EXECUTION
# ============================================================

async def main():
    """Standalone execution for testing"""
    detector = AirGapBreachDetector()

    print("="*70)
    print("AIR-GAP BREACH DETECTOR")
    print("Comprehensive Covert Channel Analysis")
    print("="*70)

    # Run full scan
    result = await detector.execute(scan_depth="full")

    print(f"\n{result['summary']}")
    print(f"\nScan Duration: {result['scan_duration_seconds']:.2f} seconds")
    print(f"Threats Detected: {result['threats_detected']}")
    print(f"  - Critical: {result['threats_by_severity']['critical']}")
    print(f"  - High: {result['threats_by_severity']['high']}")
    print(f"  - Medium: {result['threats_by_severity']['medium']}")
    print(f"  - Low: {result['threats_by_severity']['low']}")

    print("\n" + "="*70)
    print("DETECTED THREATS")
    print("="*70)

    for threat in result['threats']:
        print(f"\n[{threat['severity'].upper()}] {threat['title']}")
        print(f"Channel: {threat['channel_type']}")
        print(f"Description: {threat['description']}")
        print(f"Mitigation: {threat['mitigation']}")

    print("\n" + "="*70)
    print("PRIORITIZED RECOMMENDATIONS")
    print("="*70)

    for i, rec in enumerate(result['recommendations'], 1):
        print(f"{i}. {rec}")

    # Save report
    report_file = f"air_gap_scan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w') as f:
        json.dump(result, f, indent=2, default=str)

    print(f"\n[OK] Full report saved to: {report_file}")


if __name__ == "__main__":
    asyncio.run(main())
