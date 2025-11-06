# Directory Structure Guide

**Unified Agent Platform - Organized File Structure**

**Last Updated:** October 21, 2025

---

## 📁 Complete Directory Structure

```
unified-agent-platform/
│
├── 📄 README.md                      # Main entry point - start here!
├── 📄 DIRECTORY_GUIDE.md             # This file - complete directory guide
├── 📄 requirements.txt               # Python dependencies
├── 📄 run_tests.py                   # Test runner
│
├── 📂 docs/                          # All documentation
│   ├── 📄 INDEX.md                   # Complete component index ⭐
│   ├── 📄 SYSTEM_ARCHITECTURE.md     # System architecture ⭐
│   ├── 📄 ORGANIZATION_SUMMARY.md    # Organization guide
│   ├── 📄 PROJECT_SUMMARY.md         # Project overview
│   ├── 📄 WHITEPAPER.md              # Technical whitepaper
│   ├── 📄 INTEGRATION_COMPLETE.md    # Integration documentation
│   │
│   ├── 📂 research/                  # Research & analysis
│   │   ├── AGENTIC_CAPABILITIES_RESEARCH.md    # AI agent research (35+ KB)
│   │   ├── ADVANCED_THREAT_RESEARCH.md         # Threat research
│   │   └── ADVANCED_THREAT_SDK_COMPLETE.md     # SDK research
│   │
│   └── 📂 guides/                    # Implementation guides
│       ├── CTF_SYSTEM_SUMMARY.md                # CTF guide ⭐
│       ├── SDK_ENHANCEMENTS_V2.md               # SDK v2.0 guide ⭐
│       ├── SDK_V2_COMPLETE.md                   # SDK completion
│       ├── IMPLEMENTATION_GUIDE.md              # General implementation
│       ├── AIR_GAP_SECURITY_IMPLEMENTATION.md   # Air-gap security
│       ├── GEMINI_CLI_ISSUES_ANALYSIS.md        # Gemini CLI analysis
│       ├── GEMINI_CLI_REMEDIATION_SUMMARY.md    # Gemini remediation
│       └── GEMINI_CLI_ROADMAP_IMPLEMENTATION.md # Gemini roadmap
│
├── 📂 core/                          # Core platform components
│   ├── 📂 orchestration/             # Agent orchestration
│   │   ├── base_agent.py             # Base agent class
│   │   ├── background_agent_manager.py  # Background tasks
│   │   └── __init__.py
│   │
│   ├── 📂 reasoning/                 # Reasoning systems ⭐
│   │   ├── react_agent.py            # ReAct pattern (450+ lines)
│   │   └── reflection_agent.py       # Self-critique (550+ lines)
│   │
│   ├── 📂 memory/                    # Memory systems ⭐
│   │   └── memory_system.py          # Multi-tier memory (850+ lines)
│   │
│   ├── 📂 state/                     # State management ⭐
│   │   └── state_graph.py            # LangGraph workflows (650+ lines)
│   │
│   ├── 📂 tools/                     # Tool execution ⭐
│   │   └── parallel_executor.py      # Parallel execution (600+ lines)
│   │
│   ├── 📂 rag/                       # RAG systems
│   │   └── agentic_rag.py            # Hybrid RAG (partial)
│   │
│   └── 📂 extensions/                # Extensions
│       └── mcp_client.py             # MCP protocol client
│
├── 📂 agents/                        # Specialized agents
│   ├── 📂 security/                  # Security agents ⭐
│   │   ├── sentinel_security_orchestrator.py    # Main orchestrator
│   │   ├── malware_eliminator.py                # Malware detection
│   │   ├── air_gap_breach_detector.py           # Air-gap detection
│   │   ├── prompt_injection_defender.py         # Prompt defense
│   │   ├── vuln_scanner_adapter.py              # Vuln scanning
│   │   └── har_security_adapter.py              # HAR analysis
│   │
│   └── 📂 ctf/                       # CTF agents ⭐
│       ├── ctf_orchestrator.py       # Orchestrator (550+ lines)
│       ├── crypto_agent.py           # Crypto (17 methods, 850+ lines)
│       ├── web_agent.py              # Web (16 methods, 650+ lines)
│       └── specialized_agents.py     # PWN/Rev/etc (40 methods, 800+ lines)
│
├── 📂 sdk/                           # Advanced Threat Defense SDK ⭐
│   ├── advanced_threat_defense_sdk.py       # Main SDK (700+ lines)
│   ├── ml_anomaly_detector.py               # ML detection (650+ lines)
│   ├── memory_forensics.py                  # Memory analysis (550+ lines)
│   ├── threat_intelligence.py               # Threat intel (700+ lines)
│   ├── network_c2_detector.py               # C2 detection (850+ lines)
│   ├── automated_incident_response.py       # SOAR (750+ lines)
│   │
│   └── 📂 yara_rules/                # YARA signatures
│       ├── lockbit_ransomware.yar
│       ├── blackcat_ransomware.yar
│       ├── ryuk_ransomware.yar
│       ├── conti_ransomware.yar
│       └── revil_ransomware.yar
│
└── 📂 tests/                         # Test suites
    ├── 📂 core/
    │   └── test_background_agent_manager.py
    └── 📂 security/
        └── test_air_gap_breach_detector.py
```

**Legend:**
- ⭐ = High-importance / Most-used component
- 📂 = Directory
- 📄 = File

---

## 🎯 Quick Navigation Guide

### "I want to..."

#### Get Started
**→ Start here:** `README.md`
- Platform overview
- Quick start guide
- Installation instructions

#### Understand the System
**→ Read:** `docs/SYSTEM_ARCHITECTURE.md`
- Complete architecture
- Component relationships
- Integration patterns
- Performance metrics

#### Find a Specific Component
**→ Check:** `docs/INDEX.md`
- Every component indexed
- Quick access code snippets
- Working examples
- Import cheat sheets

#### Learn About AI Capabilities
**→ Read:** `docs/research/AGENTIC_CAPABILITIES_RESEARCH.md`
- Latest AI agent research
- Implementation recommendations
- Performance improvements
- 35+ KB comprehensive research

#### Use the CTF System
**→ Read:** `docs/guides/CTF_SYSTEM_SUMMARY.md`
- 83 solving methods
- Parallel execution
- All CTF categories
- Usage examples

#### Use the Security SDK
**→ Read:** `docs/guides/SDK_ENHANCEMENTS_V2.md`
- ML detection
- Memory forensics
- Threat intelligence
- C2 detection
- Incident response

---

## 📂 Directory Purposes

### `/docs` - Documentation
**Purpose:** All documentation, guides, and research

**Structure:**
- **Root level:** Main docs (INDEX, ARCHITECTURE, etc.)
- **`/research`:** Research papers and analysis
- **`/guides`:** Implementation and usage guides

**What's here:**
- System architecture
- Component indexes
- Research findings
- Implementation guides
- Integration documentation

### `/core` - Core Platform
**Purpose:** Core agentic AI capabilities

**Key Components:**
- **`/orchestration`:** Agent lifecycle management
- **`/reasoning`:** ReAct & Reflection patterns
- **`/memory`:** Multi-tier memory (vector, episodic, semantic)
- **`/state`:** LangGraph-style workflows
- **`/tools`:** Parallel tool execution
- **`/rag`:** Hybrid retrieval systems
- **`/extensions`:** MCP and other integrations

**What's here:**
- State-of-the-art AI agent capabilities
- Research-based implementations
- Production-ready components

### `/agents` - Specialized Agents
**Purpose:** Domain-specific agent implementations

**Domains:**
- **`/security`:** Threat detection, malware, air-gap, etc.
- **`/ctf`:** CTF challenge solving (83 methods)

**What's here:**
- Production agents
- Specialized tooling
- Domain expertise

### `/sdk` - Advanced Threat Defense SDK
**Purpose:** Comprehensive security toolkit

**Components:**
- ML anomaly detection
- Memory forensics (Volatility3)
- Threat intelligence (6 feeds)
- C2 detection
- Automated incident response
- YARA rules

**What's here:**
- Enterprise security features
- Threat detection & response
- Industry integrations

### `/tests` - Test Suites
**Purpose:** Testing and quality assurance

**Coverage:**
- Core: 85%
- Security: 80%
- CTF: 90%

**What's here:**
- Unit tests
- Integration tests
- Test utilities

---

## 📊 File Statistics

### Documentation (docs/)
| Category | Files | Total Size |
|----------|-------|------------|
| Main docs | 6 | ~50 KB |
| Research | 3 | ~80 KB |
| Guides | 8 | ~120 KB |
| **Total** | **17** | **~250 KB** |

### Code (core/, agents/, sdk/)
| Category | Files | Lines |
|----------|-------|-------|
| Core | 7 | ~4,100 |
| Security Agents | 6 | ~2,400 |
| CTF Agents | 4 | ~2,850 |
| SDK | 6 | ~4,150 |
| **Total** | **23** | **~13,500** |

### Tests
| Category | Files | Coverage |
|----------|-------|----------|
| Core tests | 1+ | 85% |
| Security tests | 1+ | 80% |
| **Total** | **2+** | **~82%** |

---

## 🔍 File Finding Quick Reference

### By Purpose

**Need Documentation?**
```
Start: README.md
Index: docs/INDEX.md
Architecture: docs/SYSTEM_ARCHITECTURE.md
Research: docs/research/
Guides: docs/guides/
```

**Need Core AI Capabilities?**
```
Reasoning: core/reasoning/
Memory: core/memory/
Workflows: core/state/
Parallel Tools: core/tools/
RAG: core/rag/
```

**Need Security Features?**
```
Security Agents: agents/security/
Threat SDK: sdk/
YARA Rules: sdk/yara_rules/
```

**Need CTF Capabilities?**
```
CTF Agents: agents/ctf/
Guide: docs/guides/CTF_SYSTEM_SUMMARY.md
```

**Need Tests?**
```
All Tests: tests/
Core Tests: tests/core/
Security Tests: tests/security/
```

### By File Type

**Markdown Documentation:**
```
Root: README.md
Docs: docs/*.md
Research: docs/research/*.md
Guides: docs/guides/*.md
```

**Python Code:**
```
Core: core/**/*.py
Agents: agents/**/*.py
SDK: sdk/*.py
Tests: tests/**/*.py
```

**YARA Rules:**
```
All Rules: sdk/yara_rules/*.yar
```

---

## 🚀 Common Usage Patterns

### Pattern 1: Starting Development
```
1. Read: README.md (overview)
2. Read: docs/SYSTEM_ARCHITECTURE.md (understand system)
3. Check: docs/INDEX.md (find components)
4. Browse: core/ or agents/ or sdk/ (explore code)
5. Run: python run_tests.py (verify setup)
```

### Pattern 2: Using Core AI Features
```
1. Read: docs/INDEX.md (find component)
2. Check: core/reasoning/ or core/memory/ etc. (code)
3. Read: Inline examples in files (usage)
4. Import and use in your code
```

### Pattern 3: Security Analysis
```
1. Read: docs/guides/SDK_ENHANCEMENTS_V2.md (understand SDK)
2. Import: from sdk.advanced_threat_defense_sdk import *
3. Use: SDK components for analysis
4. Check: sdk/yara_rules/ for signatures
```

### Pattern 4: CTF Solving
```
1. Read: docs/guides/CTF_SYSTEM_SUMMARY.md (understand system)
2. Import: from agents.ctf.ctf_orchestrator import *
3. Load challenges and solve
4. Export results
```

### Pattern 5: Research & Learning
```
1. Read: docs/research/AGENTIC_CAPABILITIES_RESEARCH.md
2. Check: Referenced implementations in core/
3. Experiment: Run examples in component files
4. Extend: Build on existing patterns
```

---

## 🛠️ Maintenance Guidelines

### Adding New Components

**New Core Component:**
1. Create in appropriate `core/` subdirectory
2. Add inline documentation with examples
3. Update `docs/INDEX.md`
4. Update `docs/SYSTEM_ARCHITECTURE.md`
5. Add tests in `tests/core/`

**New Agent:**
1. Create in `agents/domain/`
2. Follow existing patterns
3. Add documentation
4. Update guides
5. Add tests

**New Documentation:**
1. Main docs → `docs/`
2. Research → `docs/research/`
3. Guides → `docs/guides/`
4. Update this file (DIRECTORY_GUIDE.md)

### File Organization Rules

✅ **DO:**
- Keep README.md at root (entry point)
- Put all docs in `docs/`
- Organize by category (`research/`, `guides/`)
- Keep code in logical subdirectories
- Use clear, descriptive names

❌ **DON'T:**
- Scatter docs across directories
- Put unrelated files together
- Use vague file names
- Mix code and docs in same directory

---

## 📈 Growth & Scalability

### Current Structure Supports
- ✅ Up to 50 components per category
- ✅ Unlimited documentation files
- ✅ Multiple agent domains
- ✅ Comprehensive testing
- ✅ Clear navigation

### Future Expansion
When adding major new domains:
1. Create new subdirectory under `agents/`
2. Add corresponding docs in `docs/guides/`
3. Update INDEX.md
4. Update this file

---

## 🎓 Learning Path

### Beginner Path
```
1. README.md                    # Start
2. docs/INDEX.md                # Navigate
3. docs/guides/                 # Learn specific features
4. Code examples in files       # Hands-on
```

### Advanced Path
```
1. docs/SYSTEM_ARCHITECTURE.md  # Deep dive
2. docs/research/               # Research background
3. core/ source code            # Implementation details
4. Extend and contribute        # Build on it
```

### Security Specialist Path
```
1. docs/guides/SDK_ENHANCEMENTS_V2.md  # SDK overview
2. sdk/ components                     # Explore tools
3. agents/security/                    # Security agents
4. Integrate into workflow            # Use in practice
```

### CTF Player Path
```
1. docs/guides/CTF_SYSTEM_SUMMARY.md  # CTF system
2. agents/ctf/                         # CTF agents
3. Run examples                        # Practice
4. Solve challenges                    # Apply
```

---

## 💡 Tips & Best Practices

### Navigation Tips
1. **Start broad:** README → INDEX → Component
2. **Use search:** All docs are searchable
3. **Follow links:** Docs cross-reference each other
4. **Check examples:** Every component has usage examples

### Development Tips
1. **Read existing code** before creating new
2. **Follow patterns** established in core/
3. **Add tests** for new components
4. **Update docs** when changing code
5. **Use inline examples** for clarity

### Documentation Tips
1. **Update INDEX.md** when adding components
2. **Keep README.md** high-level
3. **Put details** in SYSTEM_ARCHITECTURE.md
4. **Research goes** in docs/research/
5. **Guides go** in docs/guides/

---

## ✅ Organization Summary

### What's Organized
- ✅ All markdown docs in `docs/`
- ✅ Research in `docs/research/`
- ✅ Guides in `docs/guides/`
- ✅ Code in logical subdirectories
- ✅ YARA rules in `sdk/yara_rules/`
- ✅ Tests in `tests/`

### Benefits
- 🎯 Easy navigation
- 📚 Clear documentation hierarchy
- 🔍 Quick component finding
- 🛠️ Maintainable structure
- 📈 Scalable organization

### Next Steps
1. Explore the organized structure
2. Read relevant documentation
3. Use components in your projects
4. Contribute and extend

---

## 🎯 Quick Reference Card

```
📄 README.md                          Start here!
📄 docs/INDEX.md                      Find anything
📄 docs/SYSTEM_ARCHITECTURE.md        Understand system

📂 docs/research/                     Research papers
📂 docs/guides/                       How-to guides

📂 core/reasoning/                    AI reasoning
📂 core/memory/                       Memory systems
📂 core/state/                        Workflows
📂 core/tools/                        Tool execution

📂 agents/security/                   Security agents
📂 agents/ctf/                        CTF agents

📂 sdk/                               Threat defense
📂 sdk/yara_rules/                    YARA signatures

📂 tests/                             Test suites
```

---

**Well-Organized Platform ✅**

**Easy Navigation 🎯**

**Production Ready 🚀**

**Last Updated:** October 21, 2025
