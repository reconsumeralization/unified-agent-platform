rule Ryuk_Ransomware {
    meta:
        description = "Detects Ryuk ransomware variants"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "critical"
        mitre_attack = "T1486"
        mitre_tactic = "TA0040"
        reference = "https://www.cisa.gov/news-events/cybersecurity-advisories/aa20-302a"

    strings:
        // Ryuk specific strings
        $ryuk1 = "RYUK" nocase
        $ryuk2 = "RyukReadMe" nocase
        $ryuk3 = "UNIQUE_ID_DO_NOT_REMOVE" nocase

        // Ransom note patterns
        $ransom1 = "Balance of Shadow Universe" nocase
        $ransom2 = "No system is safe" nocase
        $ransom3 = "RyukReadMe.txt" nocase
        $ransom4 = "bitcoin wallet" nocase

        // File extension
        $ext1 = ".RYK" nocase
        $ext2 = ".ryk" nocase

        // Import table signatures
        $imp1 = "CryptAcquireContextW" ascii
        $imp2 = "CryptGenKey" ascii
        $imp3 = "CryptEncrypt" ascii
        $imp4 = "CryptDestroyKey" ascii

        // Registry operations
        $reg1 = "SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run" wide ascii
        $reg2 = "svchost" wide ascii

        // Commands
        $cmd1 = "cmd /c \"WMIC.exe shadowcopy delete\"" nocase
        $cmd2 = "vssadmin delete shadows /all /quiet" nocase
        $cmd3 = "bcdedit /set {default} recoveryenabled no" nocase
        $cmd4 = "net stop" nocase

        // Process termination targets
        $proc1 = "sql" nocase
        $proc2 = "oracle" nocase
        $proc3 = "ocssd" nocase
        $proc4 = "dbsnmp" nocase
        $proc5 = "synctime" nocase
        $proc6 = "agntsvc" nocase
        $proc7 = "mydesktopservice" nocase
        $proc8 = "isqlplussvc" nocase

        // Network shares targeting
        $share1 = "\\\\\\C$" wide ascii
        $share2 = "\\\\\\ADMIN$" wide ascii
        $share3 = "net use" nocase

        // Hex patterns (encryption routines)
        $hex1 = { 64 A1 30 00 00 00 8B 40 0C 8B 40 14 }  // PEB access
        $hex2 = { 55 8B EC 83 EC 10 53 56 57 }  // Function prologue

    condition:
        uint16(0) == 0x5A4D and
        (
            // Strong Ryuk indicators
            (2 of ($ryuk*) and 1 of ($ransom*)) or
            (1 of ($ext*) and 2 of ($ransom*)) or
            (3 of ($imp*) and 2 of ($cmd*)) or
            (2 of ($cmd*) and 3 of ($proc*) and 1 of ($share*)) or
            (1 of ($hex*) and 2 of ($imp*) and 1 of ($ransom*))
        )
}

rule Ryuk_Wake_On_LAN {
    meta:
        description = "Detects Ryuk Wake-on-LAN lateral movement component"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "high"
        mitre_attack = "T1080"
        mitre_tactic = "TA0008"

    strings:
        $wol1 = "wake" nocase
        $wol2 = "magic packet" nocase
        $api1 = "sendto" ascii
        $api2 = "socket" ascii
        $hex_magic = { FF FF FF FF FF FF }  // WoL magic packet header

    condition:
        uint16(0) == 0x5A4D and
        (
            ($wol1 and $api1 and $api2) or
            ($hex_magic and 2 of ($api*))
        )
}
