rule BlackCat_ALPHV_Ransomware {
    meta:
        description = "Detects BlackCat (ALPHV) ransomware - Rust-based RaaS"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "critical"
        mitre_attack = "T1486"
        mitre_tactic = "TA0040"
        reference = "https://www.cisa.gov/news-events/cybersecurity-advisories/aa22-174a"

    strings:
        // BlackCat specific strings
        $blackcat1 = "ALPHV" nocase
        $blackcat2 = "BlackCat" nocase
        $blackcat3 = "alphv_" nocase

        // Ransom note content
        $ransom1 = "YOUR PERSONAL ID" nocase
        $ransom2 = "RECOVER-FILES" nocase
        $ransom3 = "Access-Key" nocase
        $ransom4 = "How to decrypt files" nocase

        // File extensions
        $ext1 = /\.(alphv|alph|blackcat)$/ nocase

        // Rust-specific patterns (BlackCat written in Rust)
        $rust1 = "core::panicking::panic" ascii
        $rust2 = "std::sys::windows" ascii
        $rust3 = "alloc::raw_vec" ascii

        // Encryption API calls
        $crypto1 = "ChaCha20" nocase
        $crypto2 = "AES-128" nocase
        $crypto3 = "CryptGenRandom" ascii

        // System commands
        $cmd1 = "vssadmin delete shadows /all /quiet" nocase
        $cmd2 = "bcdedit /set {default} bootstatuspolicy ignoreallfailures" nocase
        $cmd3 = "wmic shadowcopy delete" nocase
        $cmd4 = "fsutil behavior set SymlinkEvaluation" nocase

        // Network indicators
        $c2_pattern1 = /http[s]?:\/\/[a-z0-9]{8,}\.onion/ nocase
        $c2_pattern2 = "tor2web" nocase

        // Privilege escalation
        $priv1 = "SeDebugPrivilege" ascii
        $priv2 = "SeBackupPrivilege" ascii

    condition:
        uint16(0) == 0x5A4D and
        (
            // Strong indicators
            (2 of ($blackcat*) and 2 of ($ransom*)) or
            (3 of ($rust*) and 1 of ($crypto*) and 1 of ($cmd*)) or
            (1 of ($c2_pattern*) and 2 of ($ransom*) and 1 of ($cmd*)) or
            (2 of ($priv*) and 2 of ($cmd*) and 1 of ($crypto*))
        )
}

rule BlackCat_ExmMatter {
    meta:
        description = "Detects BlackCat's Exmatter data exfiltration tool"
        author = "Unified Agent Platform Security Team"
        date = "2025-10-21"
        threat_level = "high"
        mitre_attack = "T1048"
        mitre_tactic = "TA0010"

    strings:
        $exmatter1 = "exmatter" nocase
        $exmatter2 = "exfil" nocase
        $sftp1 = "sftp://" nocase
        $sftp2 = "put -r" nocase
        $api1 = "WinHttpOpen" ascii
        $api2 = "WinHttpConnect" ascii

    condition:
        uint16(0) == 0x5A4D and
        (
            ($exmatter1 and 1 of ($sftp*)) or
            (2 of ($api*) and $exfil)
        )
}
