rule LockBit_Ransomware {
    meta:
        description = "Detects LockBit ransomware variants (2.0, 3.0, BlackMatter)"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "critical"
        mitre_attack = "T1486"
        mitre_tactic = "TA0040"
        reference = "https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-165a"

    strings:
        // File markers
        $lockbit_ext1 = ".lockbit" nocase
        $lockbit_ext2 = ".abcd" nocase  // LockBit 2.0
        $lockbit_ext3 = ".lockbit3" nocase

        // Ransom note patterns
        $ransom1 = "LockBit" nocase
        $ransom2 = "Your files are encrypted" nocase
        $ransom3 = "Restore-My-Files.txt" nocase
        $ransom4 = "TOX ID" nocase

        // Mutex patterns
        $mutex1 = "Global\\LockBit_" wide ascii
        $mutex2 = "Global\\LockBitMutex" wide ascii

        // Registry modification
        $reg1 = "SOFTWARE\\LockBit" wide ascii
        $reg2 = "vssadmin.exe Delete Shadows" nocase

        // API calls for encryption
        $api1 = "CryptEncrypt" ascii
        $api2 = "CryptGenKey" ascii
        $api3 = "CryptAcquireContext" ascii

        // Command patterns
        $cmd1 = "bcdedit /set {default} recoveryenabled no" nocase
        $cmd2 = "wbadmin delete catalog -quiet" nocase
        $cmd3 = "wmic shadowcopy delete" nocase

        // Network indicators
        $c2_1 = "lockbitapt" nocase
        $c2_2 = ".onion" nocase

    condition:
        uint16(0) == 0x5A4D and  // MZ header
        (
            // Strong indicators
            (2 of ($lockbit_ext*) and 2 of ($ransom*)) or
            (1 of ($mutex*) and 2 of ($cmd*)) or
            (3 of ($api*) and 1 of ($reg*) and 1 of ($cmd*)) or
            (1 of ($c2_*) and 2 of ($ransom*))
        )
}

rule LockBit_StealBit {
    meta:
        description = "Detects LockBit StealBit data exfiltration tool"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "high"
        mitre_attack = "T1567"
        mitre_tactic = "TA0010"

    strings:
        $stealbit1 = "StealBit" nocase
        $stealbit2 = "exfil" nocase
        $api1 = "InternetOpenUrl" ascii
        $api2 = "HttpSendRequest" ascii
        $pattern1 = /upload.*\.php/ nocase
        $pattern2 = /data.*exfil/ nocase

    condition:
        uint16(0) == 0x5A4D and
        (
            ($stealbit1 and 1 of ($api*)) or
            (2 of ($api*) and 1 of ($pattern*))
        )
}
