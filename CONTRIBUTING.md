# Contributing to Unified Agent Platform

Thank you for your interest in contributing to the Unified Agent Platform (UAP)! We welcome contributions from the community to help make this project better.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Development Guidelines](#development-guidelines)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Documentation](#documentation)
- [Community](#community)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for all contributors. We pledge to:

- Use welcoming and inclusive language
- Be respectful of differing viewpoints and experiences
- Gracefully accept constructive criticism
- Focus on what is best for the community
- Show empathy towards other community members

### Unacceptable Behavior

- Harassment, discrimination, or offensive comments
- Personal attacks or trolling
- Publishing others' private information
- Unauthorized security testing or malicious use of the platform
- Any conduct that could reasonably be considered inappropriate

## Getting Started

### Prerequisites

Before contributing, ensure you have:

1. **Required Tools**
   ```bash
   Python 3.11+
   Git 2.30+
   Docker 24.0+
   Node.js 18+ (for dashboard contributions)
   ```

2. **Development Environment**
   ```bash
   # Fork and clone the repository
   git clone https://github.com/YOUR_USERNAME/unified-agent-platform.git
   cd unified-agent-platform

   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # Install dependencies
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies

   # Set up pre-commit hooks
   pre-commit install
   ```

3. **Configuration**
   ```bash
   # Copy environment template
   cp .env.example .env

   # Configure your local settings
   # Add your API keys for testing (optional)
   ```

### First Time Setup

1. **Read the Documentation**
   - [System Architecture](docs/SYSTEM_ARCHITECTURE.md)
   - [Component Index](docs/INDEX.md)
   - [Development Guide](docs/guides/IMPLEMENTATION_GUIDE.md)

2. **Explore the Codebase**
   ```bash
   # Review project structure
   cat DIRECTORY_GUIDE.md

   # Check existing issues
   # Visit: https://github.com/YOUR_USERNAME/unified-agent-platform/issues
   ```

3. **Run Tests**
   ```bash
   # Run all tests
   pytest tests/ -v

   # Run specific test suite
   pytest tests/core/ -v
   pytest tests/security/ -v
   ```

## How to Contribute

### Types of Contributions

We welcome various types of contributions:

1. **Bug Reports**
   - Found a bug? Please report it!
   - Use the bug report template
   - Include steps to reproduce
   - Provide system information

2. **Feature Requests**
   - Have an idea? We want to hear it!
   - Use the feature request template
   - Explain the use case
   - Describe expected behavior

3. **Code Contributions**
   - New security agents
   - Additional CTF solving methods
   - Performance improvements
   - Bug fixes
   - Documentation updates

4. **Documentation**
   - Improve existing docs
   - Add examples and tutorials
   - Fix typos and clarifications
   - Translate documentation

5. **Security Research**
   - Novel attack vectors
   - Defense mechanisms
   - Threat intelligence integrations
   - Compliance frameworks

### Finding Issues to Work On

- Check the [Issues](https://github.com/YOUR_USERNAME/unified-agent-platform/issues) page
- Look for `good first issue` labels for beginners
- Check `help wanted` labels for priority items
- Ask in discussions if unsure where to start

## Development Guidelines

### Project Structure

```
unified-agent-platform/
├── agents/              # Specialized agent implementations
│   ├── security/        # Security testing agents
│   ├── ctf/            # CTF solving agents
│   ├── cisa/           # CISA compliance agents
│   └── ...
├── core/               # Core platform components
│   ├── orchestration/  # Agent orchestration
│   ├── reasoning/      # ReAct and reflection systems
│   ├── memory/         # Memory systems
│   └── ...
├── sdk/                # Software development kits
├── api/                # API implementations
├── web/                # Web dashboard
├── tests/              # Test suites
└── docs/               # Documentation
```

### Branch Naming Convention

Use descriptive branch names:

```bash
# Feature branches
feature/add-new-crypto-method
feature/improve-parallel-execution

# Bug fix branches
fix/memory-leak-in-agent-manager
fix/ctf-timeout-issue

# Documentation branches
docs/update-api-reference
docs/add-deployment-guide

# Security branches
security/patch-vulnerability-xxx
security/improve-sandboxing
```

### Commit Message Guidelines

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```bash
# Format
<type>(<scope>): <subject>

<body>

<footer>

# Types
feat:     New feature
fix:      Bug fix
docs:     Documentation changes
style:    Code style changes (formatting, etc.)
refactor: Code refactoring
perf:     Performance improvements
test:     Adding or updating tests
chore:    Maintenance tasks
security: Security-related changes

# Examples
feat(ctf): add RSA Wiener's attack method

Implements Wiener's attack for RSA keys with small private exponents.
This method achieves 95% success rate on vulnerable keys.

Closes #123

---

fix(memory): resolve memory leak in agent cleanup

The agent manager wasn't properly releasing resources after agent
execution. This fix ensures all resources are freed.

Fixes #456

---

docs(api): update GraphQL schema examples

Added more comprehensive examples for common queries and mutations.
Includes authentication and error handling examples.
```

## Pull Request Process

### Before Submitting

1. **Ensure Code Quality**
   ```bash
   # Format code
   black .
   isort .

   # Lint code
   flake8 .
   mypy .

   # Run tests
   pytest tests/ -v --cov

   # Check security
   bandit -r . -ll
   ```

2. **Update Documentation**
   - Update relevant docs in `docs/`
   - Add docstrings to new functions/classes
   - Update README.md if adding major features
   - Update CHANGELOG.md

3. **Add Tests**
   - Write unit tests for new functionality
   - Write integration tests for complex features
   - Ensure test coverage > 80%
   - All tests must pass

### Submitting a Pull Request

1. **Create Pull Request**
   ```bash
   # Push your branch
   git push origin feature/your-feature-name

   # Open PR on GitHub
   # Use the pull request template
   ```

2. **PR Title Format**
   ```
   [Type] Brief description of changes

   Examples:
   [Feature] Add new steganography detection method
   [Fix] Resolve agent timeout in CTF orchestrator
   [Docs] Update deployment guide for Kubernetes
   ```

3. **PR Description Template**
   ```markdown
   ## Description
   Brief description of changes

   ## Motivation and Context
   Why is this change needed? What problem does it solve?

   ## Type of Change
   - [ ] Bug fix (non-breaking change)
   - [ ] New feature (non-breaking change)
   - [ ] Breaking change (fix or feature that would cause existing functionality to change)
   - [ ] Documentation update

   ## How Has This Been Tested?
   Describe the tests you ran

   ## Checklist
   - [ ] My code follows the project's style guidelines
   - [ ] I have performed a self-review of my code
   - [ ] I have commented my code, particularly in hard-to-understand areas
   - [ ] I have made corresponding changes to the documentation
   - [ ] My changes generate no new warnings
   - [ ] I have added tests that prove my fix is effective or that my feature works
   - [ ] New and existing unit tests pass locally with my changes
   - [ ] Any dependent changes have been merged and published

   ## Screenshots (if applicable)

   ## Related Issues
   Closes #123
   ```

4. **Review Process**
   - At least one maintainer must approve
   - All CI checks must pass
   - Address reviewer feedback promptly
   - Keep discussions focused and respectful

### After PR is Merged

- Delete your feature branch
- Pull latest changes from main
- Celebrate your contribution!

## Coding Standards

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some modifications:

```python
# Line length: 100 characters (not 79)
# Use double quotes for strings
# Type hints are required for all functions

# Good example
from typing import List, Dict, Optional

def analyze_vulnerability(
    target_url: str,
    scan_type: str = "full",
    timeout: int = 300
) -> Dict[str, any]:
    """
    Analyze vulnerabilities in the target URL.

    Args:
        target_url: The URL to scan
        scan_type: Type of scan to perform (full, quick, deep)
        timeout: Maximum time in seconds for the scan

    Returns:
        Dictionary containing vulnerability findings

    Raises:
        ValueError: If target_url is invalid
        TimeoutError: If scan exceeds timeout
    """
    # Implementation here
    pass
```

### Code Organization

```python
# File structure
"""
Module docstring explaining purpose.
"""

# 1. Standard library imports
import os
import sys
from typing import List, Dict

# 2. Third-party imports
import httpx
from pydantic import BaseModel

# 3. Local imports
from core.orchestration import BaseAgent
from core.tools import parallel_execute

# 4. Constants
DEFAULT_TIMEOUT = 300
MAX_RETRIES = 3

# 5. Classes
class MyAgent(BaseAgent):
    """Agent implementation."""
    pass

# 6. Functions
def helper_function():
    """Helper function."""
    pass

# 7. Main execution (if applicable)
if __name__ == "__main__":
    main()
```

### Best Practices

1. **Use Type Hints**
   ```python
   def process_data(data: List[str]) -> Dict[str, int]:
       return {item: len(item) for item in data}
   ```

2. **Write Docstrings**
   ```python
   def complex_function(param1: str, param2: int) -> bool:
       """
       One-line summary.

       Detailed explanation if needed. Can span multiple lines.

       Args:
           param1: Description of param1
           param2: Description of param2

       Returns:
           Description of return value

       Raises:
           ValueError: When param1 is empty
       """
       pass
   ```

3. **Error Handling**
   ```python
   # Be specific with exceptions
   try:
       result = risky_operation()
   except ValueError as e:
       logger.error(f"Invalid value: {e}")
       raise
   except Exception as e:
       logger.exception("Unexpected error occurred")
       raise RuntimeError(f"Operation failed: {e}") from e
   ```

4. **Logging**
   ```python
   import logging

   logger = logging.getLogger(__name__)

   # Use appropriate log levels
   logger.debug("Detailed information for debugging")
   logger.info("General information")
   logger.warning("Warning message")
   logger.error("Error occurred")
   logger.critical("Critical error")
   ```

5. **Async/Await**
   ```python
   # Use async for I/O-bound operations
   async def fetch_data(url: str) -> Dict:
       async with httpx.AsyncClient() as client:
           response = await client.get(url)
           return response.json()
   ```

## Testing Guidelines

### Test Structure

```python
# tests/test_example.py
import pytest
from unittest.mock import Mock, patch

from agents.security.vuln_scanner import VulnScannerAgent


class TestVulnScannerAgent:
    """Test suite for VulnScannerAgent."""

    @pytest.fixture
    def scanner(self):
        """Fixture to create scanner instance."""
        return VulnScannerAgent()

    @pytest.fixture
    def mock_target(self):
        """Fixture for mock target."""
        return "https://example.com"

    def test_initialization(self, scanner):
        """Test agent initializes correctly."""
        assert scanner.agent_id == "vuln-scanner"
        assert scanner.agent_type == "security"

    @pytest.mark.asyncio
    async def test_scan_success(self, scanner, mock_target):
        """Test successful scan execution."""
        result = await scanner.execute(target=mock_target)
        assert result["status"] == "success"
        assert "vulnerabilities" in result

    @pytest.mark.asyncio
    async def test_scan_with_invalid_url(self, scanner):
        """Test scan with invalid URL raises ValueError."""
        with pytest.raises(ValueError):
            await scanner.execute(target="invalid-url")

    @patch('httpx.AsyncClient.get')
    async def test_scan_with_mocked_response(self, mock_get, scanner, mock_target):
        """Test scan with mocked HTTP response."""
        mock_get.return_value.status_code = 200
        mock_get.return_value.json.return_value = {"data": "test"}

        result = await scanner.execute(target=mock_target)
        assert result["status"] == "success"
```

### Test Coverage

- Aim for > 80% code coverage
- Test happy paths and error cases
- Test edge cases and boundary conditions
- Mock external dependencies

```bash
# Run tests with coverage
pytest tests/ --cov=. --cov-report=html --cov-report=term

# View coverage report
open htmlcov/index.html
```

### Integration Tests

```python
# tests/integration/test_ctf_workflow.py
import pytest
from core.orchestration import CTFOrchestrator


@pytest.mark.integration
@pytest.mark.slow
class TestCTFWorkflow:
    """Integration tests for CTF solving workflow."""

    @pytest.mark.asyncio
    async def test_complete_ctf_workflow(self):
        """Test complete CTF challenge solving workflow."""
        orchestrator = CTFOrchestrator()

        # This test actually runs the full workflow
        result = await orchestrator.solve_challenge(
            challenge_file="tests/fixtures/sample_challenge.txt",
            category="crypto"
        )

        assert result.success is True
        assert result.flag is not None
```

## Documentation

### Documentation Standards

1. **Code Documentation**
   - All public functions/classes must have docstrings
   - Use Google-style docstrings
   - Include examples in docstrings when helpful

2. **Markdown Documentation**
   - Use clear, descriptive headings
   - Include code examples
   - Add diagrams where appropriate
   - Keep line length < 120 characters

3. **API Documentation**
   - Document all endpoints
   - Include request/response examples
   - Document error codes
   - Provide authentication examples

### Documentation Structure

```markdown
# Feature Name

## Overview
Brief description of the feature

## Use Cases
When and why to use this feature

## Quick Start
Minimal example to get started

## Detailed Usage
Comprehensive examples and explanations

## API Reference
Detailed API documentation

## Configuration
Configuration options

## Troubleshooting
Common issues and solutions

## Related
Links to related documentation
```

## Community

### Communication Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and community discussions
- **Email**: security@uap.example.com (security issues only)

### Getting Help

1. **Search Existing Issues**
   - Check if your question has been answered
   - Search closed issues too

2. **Read Documentation**
   - Review relevant docs first
   - Check examples and tutorials

3. **Ask Questions**
   - Provide context and details
   - Include code samples and error messages
   - Be specific and clear

### Recognition

We value all contributions! Contributors will be:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credited in relevant documentation

## License

By contributing to UAP, you agree that your contributions will be licensed under the MIT License.

---

## Quick Reference

### Common Commands

```bash
# Format code
black . && isort .

# Lint
flake8 . && mypy .

# Test
pytest tests/ -v

# Coverage
pytest tests/ --cov --cov-report=html

# Security check
bandit -r . -ll

# Build docs
cd docs && make html

# Run local server
docker-compose up -d
```

### Resources

- [System Architecture](docs/SYSTEM_ARCHITECTURE.md)
- [API Reference](docs/api/)
- [Examples](examples/)
- [Troubleshooting Guide](docs/TROUBLESHOOTING.md)

---

**Thank you for contributing to the Unified Agent Platform!**

Your contributions help make cybersecurity tools more accessible and effective for everyone.
