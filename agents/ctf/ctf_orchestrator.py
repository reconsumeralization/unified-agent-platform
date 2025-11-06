#!/usr/bin/env python3
"""
CTF Orchestrator Agent
======================

Coordinates multiple CTF challenge-solving agents in parallel to maximize
efficiency and coverage across different challenge types.

Challenge Categories Supported:
- Cryptography (crypto)
- Web Exploitation (web)
- Binary Exploitation (pwn)
- Reverse Engineering (reversing)
- Forensics (forensics)
- Steganography (stego)
- OSINT (osint)
- Miscellaneous (misc)

Author: Unified Agent Platform CTF Team
Date: October 21, 2025
Version: 1.0.0
"""

import asyncio
import json
import time
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict
import concurrent.futures
import subprocess


# ============================================================
# CTF CHALLENGE TYPES
# ============================================================

class ChallengeCategory(str, Enum):
    """CTF challenge categories"""
    CRYPTO = "crypto"
    WEB = "web"
    PWN = "pwn"
    REVERSING = "reversing"
    FORENSICS = "forensics"
    STEGO = "stego"
    OSINT = "osint"
    MISC = "misc"


class ChallengeDifficulty(str, Enum):
    """Challenge difficulty levels"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"


class SolveStatus(str, Enum):
    """Challenge solve status"""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SOLVED = "solved"
    FAILED = "failed"
    TIMEOUT = "timeout"


# ============================================================
# DATA STRUCTURES
# ============================================================

@dataclass
class CTFChallenge:
    """CTF challenge definition"""
    challenge_id: str
    name: str
    category: ChallengeCategory
    difficulty: ChallengeDifficulty
    points: int
    description: str
    files: List[str] = field(default_factory=list)
    url: Optional[str] = None
    host: Optional[str] = None
    port: Optional[int] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SolveAttempt:
    """Solve attempt record"""
    attempt_id: str
    challenge_id: str
    method: str
    agent: str
    status: SolveStatus
    flag: Optional[str] = None
    confidence: float = 0.0
    execution_time: float = 0.0
    output: str = ""
    error: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class CTFFlag:
    """CTF flag result"""
    flag: str
    challenge_id: str
    method: str
    confidence: float
    found_by: str
    timestamp: datetime = field(default_factory=datetime.now)


# ============================================================
# CTF ORCHESTRATOR
# ============================================================

class CTFOrchestrator:
    """
    CTF Challenge Orchestrator

    Coordinates multiple solving agents in parallel to maximize
    success rate and minimize solve time.
    """

    def __init__(self, workspace_dir: Optional[Path] = None):
        self.workspace_dir = workspace_dir or Path(__file__).parent / "ctf_workspace"
        self.workspace_dir.mkdir(exist_ok=True)

        # Challenge tracking
        self.challenges: Dict[str, CTFChallenge] = {}
        self.solve_attempts: List[SolveAttempt] = []
        self.flags: List[CTFFlag] = []

        # Agent registry
        self.agents = {}
        self._register_agents()

        # Parallel execution
        self.max_parallel_agents = 10
        self.executor = concurrent.futures.ThreadPoolExecutor(max_workers=self.max_parallel_agents)

        # Statistics
        self.total_attempts = 0
        self.successful_solves = 0
        self.failed_attempts = 0

    def _register_agents(self):
        """Register all CTF solving agents"""
        # Import agents (will be created next)
        try:
            from agents.ctf.crypto_agent import CryptoAgent
            from agents.ctf.web_agent import WebExploitAgent
            from agents.ctf.pwn_agent import BinaryExploitAgent
            from agents.ctf.reversing_agent import ReverseEngineeringAgent
            from agents.ctf.forensics_agent import ForensicsAgent
            from agents.ctf.stego_agent import SteganographyAgent
            from agents.ctf.osint_agent import OSINTAgent

            self.agents[ChallengeCategory.CRYPTO] = CryptoAgent()
            self.agents[ChallengeCategory.WEB] = WebExploitAgent()
            self.agents[ChallengeCategory.PWN] = BinaryExploitAgent()
            self.agents[ChallengeCategory.REVERSING] = ReverseEngineeringAgent()
            self.agents[ChallengeCategory.FORENSICS] = ForensicsAgent()
            self.agents[ChallengeCategory.STEGO] = SteganographyAgent()
            self.agents[ChallengeCategory.OSINT] = OSINTAgent()

            print(f"[CTF Orchestrator] Registered {len(self.agents)} specialized agents")

        except ImportError as e:
            print(f"[CTF Orchestrator] Some agents not available: {e}")

    # ============================================================
    # CHALLENGE MANAGEMENT
    # ============================================================

    def add_challenge(self, challenge: CTFChallenge):
        """Add a challenge to the queue"""
        self.challenges[challenge.challenge_id] = challenge
        print(f"[CTF Orchestrator] Added challenge: {challenge.name} ({challenge.category.value})")

    def load_challenges_from_json(self, json_file: Path):
        """Load challenges from JSON file"""
        with open(json_file, 'r') as f:
            data = json.load(f)

        for challenge_data in data.get("challenges", []):
            challenge = CTFChallenge(
                challenge_id=challenge_data["id"],
                name=challenge_data["name"],
                category=ChallengeCategory(challenge_data["category"]),
                difficulty=ChallengeDifficulty(challenge_data.get("difficulty", "medium")),
                points=challenge_data.get("points", 100),
                description=challenge_data.get("description", ""),
                files=challenge_data.get("files", []),
                url=challenge_data.get("url"),
                host=challenge_data.get("host"),
                port=challenge_data.get("port"),
                metadata=challenge_data.get("metadata", {})
            )
            self.add_challenge(challenge)

        print(f"[CTF Orchestrator] Loaded {len(self.challenges)} challenges")

    # ============================================================
    # PARALLEL SOLVING
    # ============================================================

    async def solve_challenge(
        self,
        challenge: CTFChallenge,
        timeout: int = 300
    ) -> Optional[CTFFlag]:
        """
        Solve a challenge using all applicable methods in parallel

        Args:
            challenge: Challenge to solve
            timeout: Timeout in seconds per method

        Returns:
            CTFFlag if solved, None otherwise
        """
        print(f"\n[CTF Orchestrator] Solving: {challenge.name}")
        print(f"  Category: {challenge.category.value}")
        print(f"  Difficulty: {challenge.difficulty.value}")
        print(f"  Points: {challenge.points}")

        # Get agent for this category
        agent = self.agents.get(challenge.category)
        if not agent:
            print(f"[CTF Orchestrator] No agent available for {challenge.category.value}")
            return None

        # Get all solving methods from agent
        methods = agent.get_solving_methods()
        print(f"[CTF Orchestrator] Trying {len(methods)} methods in parallel...")

        # Execute all methods in parallel
        futures = []
        for method in methods:
            future = self.executor.submit(
                self._execute_method,
                agent,
                method,
                challenge,
                timeout
            )
            futures.append((method, future))

        # Wait for first success or all completions
        flag = None
        completed = 0

        for method, future in futures:
            try:
                result = future.result(timeout=timeout)
                completed += 1

                if result and result.flag:
                    print(f"[CTF Orchestrator] ✓ SOLVED by {method}!")
                    print(f"  Flag: {result.flag}")
                    print(f"  Confidence: {result.confidence:.2%}")

                    flag = result
                    # Cancel remaining futures
                    for _, f in futures:
                        f.cancel()
                    break

            except concurrent.futures.TimeoutError:
                print(f"[CTF Orchestrator] ✗ {method} timed out")
            except Exception as e:
                print(f"[CTF Orchestrator] ✗ {method} failed: {e}")

        if flag:
            self.flags.append(flag)
            self.successful_solves += 1
        else:
            self.failed_attempts += 1
            print(f"[CTF Orchestrator] ✗ Challenge not solved ({completed}/{len(methods)} methods tried)")

        return flag

    def _execute_method(
        self,
        agent,
        method: str,
        challenge: CTFChallenge,
        timeout: int
    ) -> Optional[CTFFlag]:
        """Execute a single solving method"""
        attempt_id = f"{challenge.challenge_id}_{method}_{int(time.time())}"
        start_time = time.time()

        try:
            # Call agent method
            result = agent.solve(challenge, method, timeout)

            execution_time = time.time() - start_time

            # Record attempt
            attempt = SolveAttempt(
                attempt_id=attempt_id,
                challenge_id=challenge.challenge_id,
                method=method,
                agent=agent.__class__.__name__,
                status=SolveStatus.SOLVED if result else SolveStatus.FAILED,
                flag=result.get("flag") if result else None,
                confidence=result.get("confidence", 0.0) if result else 0.0,
                execution_time=execution_time,
                output=result.get("output", "") if result else ""
            )

            self.solve_attempts.append(attempt)
            self.total_attempts += 1

            if result and result.get("flag"):
                return CTFFlag(
                    flag=result["flag"],
                    challenge_id=challenge.challenge_id,
                    method=method,
                    confidence=result.get("confidence", 1.0),
                    found_by=agent.__class__.__name__
                )

        except Exception as e:
            execution_time = time.time() - start_time

            attempt = SolveAttempt(
                attempt_id=attempt_id,
                challenge_id=challenge.challenge_id,
                method=method,
                agent=agent.__class__.__name__,
                status=SolveStatus.FAILED,
                execution_time=execution_time,
                error=str(e)
            )

            self.solve_attempts.append(attempt)
            self.total_attempts += 1

        return None

    async def solve_all_challenges(self, timeout_per_challenge: int = 300):
        """Solve all challenges in the queue"""
        print(f"\n[CTF Orchestrator] Starting challenge solving...")
        print(f"  Total challenges: {len(self.challenges)}")
        print(f"  Max parallel agents: {self.max_parallel_agents}")
        print(f"  Timeout per challenge: {timeout_per_challenge}s")

        start_time = time.time()

        for challenge_id, challenge in self.challenges.items():
            flag = await self.solve_challenge(challenge, timeout_per_challenge)

        total_time = time.time() - start_time

        print(f"\n[CTF Orchestrator] Solving complete!")
        print(f"  Total time: {total_time:.1f}s")
        print(f"  Challenges solved: {self.successful_solves}/{len(self.challenges)}")
        print(f"  Success rate: {self.successful_solves/len(self.challenges)*100:.1f}%")

    # ============================================================
    # AUTO-CATEGORIZATION
    # ============================================================

    def auto_categorize_challenge(self, challenge: CTFChallenge) -> ChallengeCategory:
        """
        Automatically categorize challenge based on description/files

        Args:
            challenge: Challenge to categorize

        Returns:
            Detected category
        """
        description = challenge.description.lower()
        files = [f.lower() for f in challenge.files]

        # Keyword matching
        if any(word in description for word in ["decrypt", "cipher", "rsa", "aes", "hash", "encode"]):
            return ChallengeCategory.CRYPTO

        if any(word in description for word in ["web", "sql", "xss", "ssrf", "lfi", "rce"]):
            return ChallengeCategory.WEB

        if any(word in description for word in ["binary", "exploit", "pwn", "buffer overflow", "rop"]):
            return ChallengeCategory.PWN

        if any(word in description for word in ["reverse", "assembly", "decompile", "obfuscate"]):
            return ChallengeCategory.REVERSING

        if any(ext in str(files) for ext in [".pcap", ".mem", ".dd", ".raw"]):
            return ChallengeCategory.FORENSICS

        if any(ext in str(files) for ext in [".png", ".jpg", ".wav", ".mp3"]):
            return ChallengeCategory.STEGO

        if any(word in description for word in ["google", "search", "social", "username", "email"]):
            return ChallengeCategory.OSINT

        return ChallengeCategory.MISC

    # ============================================================
    # REPORTING
    # ============================================================

    def generate_report(self) -> Dict[str, Any]:
        """Generate comprehensive CTF report"""
        # Calculate statistics
        solve_times = [a.execution_time for a in self.solve_attempts if a.status == SolveStatus.SOLVED]
        avg_solve_time = sum(solve_times) / len(solve_times) if solve_times else 0

        # Attempts by category
        attempts_by_category = defaultdict(int)
        for attempt in self.solve_attempts:
            challenge = self.challenges.get(attempt.challenge_id)
            if challenge:
                attempts_by_category[challenge.category.value] += 1

        # Flags by method
        flags_by_method = defaultdict(int)
        for flag in self.flags:
            flags_by_method[flag.method] += 1

        return {
            "ctf_orchestrator": {
                "total_challenges": len(self.challenges),
                "challenges_solved": self.successful_solves,
                "challenges_failed": self.failed_attempts,
                "success_rate": self.successful_solves / len(self.challenges) if self.challenges else 0,
                "total_attempts": self.total_attempts,
                "average_solve_time": avg_solve_time,
                "total_points": sum(c.points for c in self.challenges.values() if any(f.challenge_id == c.challenge_id for f in self.flags)),
                "attempts_by_category": dict(attempts_by_category),
                "flags_by_method": dict(flags_by_method),
                "agents_available": len(self.agents),
                "flags": [
                    {
                        "challenge_id": f.challenge_id,
                        "flag": f.flag,
                        "method": f.method,
                        "confidence": f.confidence,
                        "found_by": f.found_by
                    }
                    for f in self.flags
                ]
            }
        }

    def export_flags(self, output_file: Path):
        """Export all flags to file"""
        with open(output_file, 'w') as f:
            for flag in self.flags:
                challenge = self.challenges.get(flag.challenge_id)
                f.write(f"{challenge.name if challenge else flag.challenge_id}: {flag.flag}\n")

        print(f"[CTF Orchestrator] Exported {len(self.flags)} flags to {output_file}")

    def export_report(self, output_file: Path):
        """Export detailed report"""
        report = self.generate_report()

        with open(output_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        print(f"[CTF Orchestrator] Exported report to {output_file}")


# ============================================================
# EXAMPLE USAGE
# ============================================================

async def main():
    """Example CTF orchestrator usage"""
    print("="*70)
    print("CTF ORCHESTRATOR AGENT")
    print("Parallel Challenge Solving System")
    print("="*70)

    orchestrator = CTFOrchestrator()

    # Example: Add sample challenges
    challenges = [
        CTFChallenge(
            challenge_id="crypto1",
            name="Caesar Says Hello",
            category=ChallengeCategory.CRYPTO,
            difficulty=ChallengeDifficulty.EASY,
            points=100,
            description="Decrypt this: Khoor Zruog!",
            metadata={"ciphertext": "Khoor Zruog!"}
        ),
        CTFChallenge(
            challenge_id="web1",
            name="SQL Injection 101",
            category=ChallengeCategory.WEB,
            difficulty=ChallengeDifficulty.MEDIUM,
            points=200,
            description="Find the admin password",
            url="http://ctf.example.com/login"
        ),
        CTFChallenge(
            challenge_id="stego1",
            name="Hidden Message",
            category=ChallengeCategory.STEGO,
            difficulty=ChallengeDifficulty.MEDIUM,
            points=150,
            description="Find the hidden flag in the image",
            files=["image.png"]
        )
    ]

    for challenge in challenges:
        orchestrator.add_challenge(challenge)

    # Solve all challenges
    # await orchestrator.solve_all_challenges()

    # Generate report
    report = orchestrator.generate_report()
    print(f"\n[Report]")
    print(f"Agents Available: {report['ctf_orchestrator']['agents_available']}")
    print(f"Total Challenges: {report['ctf_orchestrator']['total_challenges']}")


if __name__ == "__main__":
    asyncio.run(main())
