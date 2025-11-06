rule REvil_Sodinokibi_Ransomware {
    meta:
        description = "Detects REvil (Sodinokibi) ransomware"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "critical"
        mitre_attack = "T1486"
        mitre_tactic = "TA0040"
        reference = "https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-131a"

    strings:
        // REvil specific strings
        $revil1 = "sodinokibi" nocase
        $revil2 = "REvil" nocase
        $revil3 = "sodin" nocase

        // Ransom note patterns
        $ransom1 = "readme.txt" nocase
        $ransom2 = "your files are encrypted" nocase
        $ransom3 = "personal extension" nocase
        $ransom4 = "stat-decryptor" nocase
        $ransom5 = "---BEGIN PUBLIC KEY---" nocase

        // Configuration markers
        $cfg1 = "\"pid\":\"" ascii
        $cfg2 = "\"sub\":\"" ascii
        $cfg3 = "\"dbg\":false" ascii
        $cfg4 = "\"fast\":true" ascii
        $cfg5 = "\"wipe\":true" ascii

        // File extension pattern
        $ext_pattern = /\.[a-z0-9]{5,10}$/ nocase

        // Encryption API
        $api1 = "CryptAcquireContextA" ascii
        $api2 = "CryptGenKey" ascii
        $api3 = "CryptEncrypt" ascii
        $api4 = "CryptImportKey" ascii
        $api5 = "BCryptGenRandom" ascii

        // System modification commands
        $cmd1 = "vssadmin Delete Shadows /All /Quiet" nocase
        $cmd2 = "bcdedit /set {default} recoveryenabled No" nocase
        $cmd3 = "bcdedit /set {default} bootstatuspolicy ignoreallfailures" nocase
        $cmd4 = "wbadmin DELETE SYSTEMSTATEBACKUP" nocase
        $cmd5 = "wbadmin DELETE SYSTEMSTATEBACKUP -deleteOldest" nocase

        // Network spreading
        $net1 = "net use \\\\%s\\IPC$" wide ascii
        $net2 = "\\\\%s\\admin$" wide ascii
        $net3 = "cmd.exe /c \\\"%s\\\\%s\"" wide ascii

        // Process termination targets
        $proc1 = "msftesql" nocase
        $proc2 = "sqlagent" nocase
        $proc3 = "sqlbrowser" nocase
        $proc4 = "sqlwriter" nocase
        $proc5 = "oracle" nocase
        $proc6 = "ocssd" nocase
        $proc7 = "dbsnmp" nocase
        $proc8 = "synctime" nocase
        $proc9 = "mydesktopqos" nocase
        $proc10 = "isqlplussvc" nocase

        // Hex patterns
        $hex1 = { 8B 45 ?? 33 D2 F7 75 ?? 8B 45 ?? 8A 04 10 }  // Encryption loop
        $hex2 = { 48 89 5C 24 10 57 48 83 EC 20 48 8B DA }  // Function prologue
        $hex3 = { E8 ?? ?? ?? ?? 48 8D 0D ?? ?? ?? ?? E8 }  // Call pattern

        // JSON configuration pattern
        $json_pattern = /\{\"pid\":\"\w{32}\",\"sub\":\"\d{1,5}\"/

    condition:
        uint16(0) == 0x5A4D and
        (
            // Strong REvil indicators
            (2 of ($revil*) and 2 of ($ransom*)) or
            (3 of ($cfg*) and 2 of ($api*)) or
            (3 of ($cmd*) and 2 of ($api*) and 1 of ($net*)) or
            (4 of ($proc*) and 2 of ($cmd*)) or
            ($json_pattern and 2 of ($api*)) or
            (2 of ($hex*) and 3 of ($api*) and 1 of ($cmd*))
        ) and
        filesize < 10MB
}

rule REvil_PowerShell_Dropper {
    meta:
        description = "Detects REvil PowerShell dropper/loader"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "high"
        mitre_attack = "T1059.001"
        mitre_tactic = "TA0002"

    strings:
        $ps1 = "powershell" nocase
        $ps2 = "-encodedcommand" nocase
        $ps3 = "-windowstyle hidden" nocase
        $ps4 = "FromBase64String" nocase
        $ps5 = "System.Reflection.Assembly" nocase
        $ps6 = "Load(" nocase
        $revil_marker = "sodin" nocase

    condition:
        4 of ($ps*) and $revil_marker
}

rule REvil_Network_Propagation {
    meta:
        description = "Detects REvil network propagation module"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "high"
        mitre_attack = "T1021"
        mitre_tactic = "TA0008"

    strings:
        $smb1 = "SMB" nocase
        $smb2 = "\\\\%s\\admin$" wide ascii
        $wmi1 = "Win32_Process" wide ascii
        $wmi2 = "Create" wide ascii
        $api1 = "NetShareEnum" ascii
        $api2 = "NetServerEnum" ascii

    condition:
        uint16(0) == 0x5A4D and
        (
            (2 of ($smb*) and 2 of ($wmi*)) or
            (2 of ($api*) and 1 of ($smb*))
        )
}
