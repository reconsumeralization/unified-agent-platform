rule Conti_Ransomware {
    meta:
        description = "Detects Conti ransomware (v2, v3)"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "critical"
        mitre_attack = "T1486"
        mitre_tactic = "TA0040"
        reference = "https://www.cisa.gov/news-events/cybersecurity-advisories/aa21-265a"

    strings:
        // Conti specific markers
        $conti1 = "CONTI" nocase
        $conti2 = ".CONTI" nocase
        $conti3 = "conti_v" nocase

        // Ransom note
        $ransom1 = "All of your files are currently encrypted" nocase
        $ransom2 = "CONTI_README" nocase
        $ransom3 = "CONTI_LOG.txt" nocase
        $ransom4 = "Do not try to decrypt" nocase
        $ransom5 = "contact us via TOX" nocase

        // Encryption markers
        $marker1 = "conti_magic" ascii
        $marker2 = { 43 4F 4E 54 49 }  // "CONTI" in hex

        // API imports
        $api1 = "CryptGenRandom" ascii
        $api2 = "CryptImportKey" ascii
        $api3 = "CryptEncrypt" ascii
        $api4 = "BCryptGenRandom" ascii

        // System commands
        $cmd1 = "vssadmin.exe delete shadows /all /quiet" nocase
        $cmd2 = "wmic.exe shadowcopy delete" nocase
        $cmd3 = "bcdedit /set {default} bootstatuspolicy ignoreallfailures" nocase
        $cmd4 = "bcdedit /set {default} recoveryenabled no" nocase

        // Network activity
        $net1 = "\\\\%s\\admin$" wide ascii
        $net2 = "\\\\%s\\c$" wide ascii
        $net3 = "net use" nocase

        // Process termination
        $kill1 = "taskkill /IM" nocase
        $kill2 = "sql.exe" nocase
        $kill3 = "oracle.exe" nocase
        $kill4 = "ocssd.exe" nocase

        // Mutex
        $mutex1 = "hsfjuukjzloqplmn" wide ascii
        $mutex2 = "jkdnefjkdsfpierjgbng" wide ascii

        // String obfuscation patterns
        $obf1 = { 8A ?? 32 ?? 88 ?? ?? ?? }  // XOR encryption
        $obf2 = { C1 ?? 04 }  // Bit shift operations

    condition:
        uint16(0) == 0x5A4D and
        (
            // Strong Conti indicators
            (2 of ($conti*) and 2 of ($ransom*)) or
            (1 of ($marker*) and 2 of ($cmd*)) or
            (3 of ($api*) and 2 of ($cmd*) and 1 of ($net*)) or
            (1 of ($mutex*) and 2 of ($ransom*)) or
            (2 of ($kill*) and 2 of ($cmd*) and 1 of ($api*))
        ) and
        filesize < 5MB
}

rule Conti_Locker {
    meta:
        description = "Detects Conti Locker encryption component"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "critical"
        mitre_attack = "T1486"

    strings:
        $locker1 = "locker" nocase
        $aes1 = "AES-256" nocase
        $rsa1 = "RSA-4096" nocase
        $api1 = "CryptAcquireContext" ascii
        $api2 = "CryptCreateHash" ascii

    condition:
        uint16(0) == 0x5A4D and
        $locker1 and
        (($aes1 or $rsa1) and 2 of ($api*))
}
