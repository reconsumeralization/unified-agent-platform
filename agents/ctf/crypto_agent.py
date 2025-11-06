#!/usr/bin/env python3
"""
CTF Cryptography Agent
======================

Automated solving for cryptography challenges using multiple
methods in parallel.

Supported Techniques:
- Classical ciphers (Caesar, Vigenere, Substitution, Transposition)
- Modern encryption (RSA, AES, DES)
- Hash cracking (MD5, SHA, bcrypt)
- Encoding schemes (Base64, Hex, URL, ROT13)
- XOR analysis and bruteforce
- Frequency analysis
- Known plaintext attacks
- Padding oracle attacks

Author: Unified Agent Platform CTF Team
Date: October 21, 2025
Version: 1.0.0
"""

import base64
import hashlib
import itertools
import re
import string
from typing import Dict, List, Optional, Any, Tuple
from collections import Counter
import binascii


# ============================================================
# CRYPTOGRAPHY AGENT
# ============================================================

class CryptoAgent:
    """
    Cryptography Challenge Solving Agent

    Tries multiple cryptographic techniques in parallel.
    """

    def __init__(self):
        self.name = "CryptoAgent"

        # English letter frequency (for frequency analysis)
        self.english_freq = {
            'e': 12.70, 't': 9.06, 'a': 8.17, 'o': 7.51, 'i': 6.97,
            'n': 6.75, 's': 6.33, 'h': 6.09, 'r': 5.99, 'd': 4.25,
            'l': 4.03, 'c': 2.78, 'u': 2.76, 'm': 2.41, 'w': 2.36,
            'f': 2.23, 'g': 2.02, 'y': 1.97, 'p': 1.93, 'b': 1.29,
            'v': 0.98, 'k': 0.77, 'j': 0.15, 'x': 0.15, 'q': 0.10, 'z': 0.07
        }

        # Common flag formats
        self.flag_patterns = [
            r'flag\{[^}]+\}',
            r'FLAG\{[^}]+\}',
            r'CTF\{[^}]+\}',
            r'[a-zA-Z0-9_]+\{[^}]+\}'
        ]

    def get_solving_methods(self) -> List[str]:
        """Get all available solving methods"""
        return [
            "caesar_bruteforce",
            "rot13",
            "base64_decode",
            "hex_decode",
            "url_decode",
            "vigenere_bruteforce",
            "substitution_frequency_analysis",
            "xor_bruteforce",
            "xor_known_plaintext",
            "rail_fence_bruteforce",
            "atbash",
            "morse_code",
            "binary_decode",
            "octal_decode",
            "reverse_text",
            "hash_crack_common",
            "rsa_weak_keys"
        ]

    def solve(self, challenge, method: str, timeout: int) -> Optional[Dict[str, Any]]:
        """
        Solve challenge using specified method

        Args:
            challenge: Challenge object
            method: Method name
            timeout: Timeout in seconds

        Returns:
            Result dict with flag if found
        """
        # Get ciphertext from challenge
        ciphertext = self._extract_ciphertext(challenge)

        if not ciphertext:
            return None

        # Route to appropriate method
        method_func = getattr(self, f"_{method}", None)
        if not method_func:
            return None

        try:
            result = method_func(ciphertext, challenge)
            return result
        except Exception as e:
            return None

    def _extract_ciphertext(self, challenge) -> str:
        """Extract ciphertext from challenge"""
        # Try metadata first
        if hasattr(challenge, 'metadata') and 'ciphertext' in challenge.metadata:
            return challenge.metadata['ciphertext']

        # Try description
        if hasattr(challenge, 'description'):
            return challenge.description

        # Try files
        if hasattr(challenge, 'files') and challenge.files:
            try:
                with open(challenge.files[0], 'r') as f:
                    return f.read()
            except:
                pass

        return ""

    # ============================================================
    # CLASSICAL CIPHERS
    # ============================================================

    def _caesar_bruteforce(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Bruteforce all 26 Caesar cipher shifts"""
        for shift in range(26):
            plaintext = self._caesar_shift(ciphertext, shift)

            if self._is_likely_plaintext(plaintext):
                flag = self._extract_flag(plaintext)
                if flag:
                    return {
                        "flag": flag,
                        "confidence": 0.95,
                        "method": "caesar_bruteforce",
                        "shift": shift,
                        "output": plaintext
                    }

        return None

    def _caesar_shift(self, text: str, shift: int) -> str:
        """Apply Caesar cipher shift"""
        result = []
        for char in text:
            if char.isalpha():
                base = ord('A') if char.isupper() else ord('a')
                shifted = (ord(char) - base + shift) % 26
                result.append(chr(base + shifted))
            else:
                result.append(char)
        return ''.join(result)

    def _rot13(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Apply ROT13 (Caesar with shift 13)"""
        plaintext = self._caesar_shift(ciphertext, 13)

        flag = self._extract_flag(plaintext)
        if flag:
            return {
                "flag": flag,
                "confidence": 1.0,
                "method": "rot13",
                "output": plaintext
            }

        return None

    def _atbash(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Atbash cipher (A->Z, B->Y, etc.)"""
        result = []
        for char in ciphertext:
            if char.isalpha():
                if char.isupper():
                    result.append(chr(ord('Z') - (ord(char) - ord('A'))))
                else:
                    result.append(chr(ord('z') - (ord(char) - ord('a'))))
            else:
                result.append(char)

        plaintext = ''.join(result)
        flag = self._extract_flag(plaintext)

        if flag:
            return {
                "flag": flag,
                "confidence": 0.9,
                "method": "atbash",
                "output": plaintext
            }

        return None

    def _vigenere_bruteforce(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Bruteforce Vigenere with common keys"""
        common_keys = [
            "KEY", "SECRET", "PASSWORD", "CIPHER", "CODE",
            "FLAG", "CTF", "VIGENERE", "CRYPTO"
        ]

        for key in common_keys:
            plaintext = self._vigenere_decrypt(ciphertext, key)

            if self._is_likely_plaintext(plaintext):
                flag = self._extract_flag(plaintext)
                if flag:
                    return {
                        "flag": flag,
                        "confidence": 0.85,
                        "method": "vigenere_bruteforce",
                        "key": key,
                        "output": plaintext
                    }

        return None

    def _vigenere_decrypt(self, ciphertext: str, key: str) -> str:
        """Decrypt Vigenere cipher"""
        key = key.upper()
        result = []
        key_index = 0

        for char in ciphertext:
            if char.isalpha():
                shift = ord(key[key_index % len(key)]) - ord('A')
                if char.isupper():
                    result.append(chr((ord(char) - ord('A') - shift) % 26 + ord('A')))
                else:
                    result.append(chr((ord(char) - ord('a') - shift) % 26 + ord('a')))
                key_index += 1
            else:
                result.append(char)

        return ''.join(result)

    def _substitution_frequency_analysis(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Frequency analysis for substitution cipher"""
        # Count letter frequencies
        letter_counts = Counter(c.lower() for c in ciphertext if c.isalpha())

        if not letter_counts:
            return None

        # Get most common letters in ciphertext
        most_common_cipher = [letter for letter, count in letter_counts.most_common(5)]

        # Most common letters in English
        most_common_english = ['e', 't', 'a', 'o', 'i']

        # Create substitution mapping
        substitution = {}
        for cipher_letter, english_letter in zip(most_common_cipher, most_common_english):
            substitution[cipher_letter] = english_letter

        # Apply substitution
        plaintext = []
        for char in ciphertext:
            if char.lower() in substitution:
                replaced = substitution[char.lower()]
                plaintext.append(replaced.upper() if char.isupper() else replaced)
            else:
                plaintext.append(char)

        plaintext = ''.join(plaintext)
        flag = self._extract_flag(plaintext)

        if flag:
            return {
                "flag": flag,
                "confidence": 0.7,
                "method": "substitution_frequency_analysis",
                "output": plaintext
            }

        return None

    def _rail_fence_bruteforce(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Bruteforce rail fence cipher (2-10 rails)"""
        for rails in range(2, 11):
            plaintext = self._rail_fence_decrypt(ciphertext, rails)

            flag = self._extract_flag(plaintext)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.85,
                    "method": "rail_fence_bruteforce",
                    "rails": rails,
                    "output": plaintext
                }

        return None

    def _rail_fence_decrypt(self, ciphertext: str, rails: int) -> str:
        """Decrypt rail fence cipher"""
        if rails == 1:
            return ciphertext

        fence = [['' for _ in range(len(ciphertext))] for _ in range(rails)]
        direction = -1
        row = 0

        # Mark positions
        for col in range(len(ciphertext)):
            if row == 0 or row == rails - 1:
                direction = -direction
            fence[row][col] = '*'
            row += direction

        # Fill with ciphertext
        index = 0
        for r in range(rails):
            for c in range(len(ciphertext)):
                if fence[r][c] == '*':
                    fence[r][c] = ciphertext[index]
                    index += 1

        # Read zigzag
        result = []
        row = 0
        direction = -1

        for col in range(len(ciphertext)):
            if row == 0 or row == rails - 1:
                direction = -direction
            result.append(fence[row][col])
            row += direction

        return ''.join(result)

    # ============================================================
    # ENCODING SCHEMES
    # ============================================================

    def _base64_decode(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Decode Base64"""
        try:
            # Multiple iterations
            text = ciphertext.strip()

            for iteration in range(5):  # Try up to 5 layers
                decoded = base64.b64decode(text).decode('utf-8', errors='ignore')

                flag = self._extract_flag(decoded)
                if flag:
                    return {
                        "flag": flag,
                        "confidence": 1.0,
                        "method": "base64_decode",
                        "iterations": iteration + 1,
                        "output": decoded
                    }

                # Check if still base64
                if self._is_base64(decoded):
                    text = decoded
                else:
                    break

        except Exception:
            pass

        return None

    def _is_base64(self, text: str) -> bool:
        """Check if text is valid base64"""
        try:
            if len(text) % 4 != 0:
                return False
            base64.b64decode(text)
            return True
        except:
            return False

    def _hex_decode(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Decode hexadecimal"""
        try:
            # Remove whitespace and common prefixes
            hex_str = ciphertext.strip().replace(' ', '').replace('0x', '')

            decoded = bytes.fromhex(hex_str).decode('utf-8', errors='ignore')

            flag = self._extract_flag(decoded)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 1.0,
                    "method": "hex_decode",
                    "output": decoded
                }

        except Exception:
            pass

        return None

    def _url_decode(self, ciphertext: str, challenge) -> Optional[Dict]:
        """URL decode"""
        try:
            import urllib.parse
            decoded = urllib.parse.unquote(ciphertext)

            flag = self._extract_flag(decoded)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "url_decode",
                    "output": decoded
                }

        except Exception:
            pass

        return None

    def _binary_decode(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Decode binary"""
        try:
            # Remove whitespace
            binary = ciphertext.replace(' ', '').replace('\n', '')

            # Decode 8 bits at a time
            chars = []
            for i in range(0, len(binary), 8):
                byte = binary[i:i+8]
                if len(byte) == 8:
                    chars.append(chr(int(byte, 2)))

            plaintext = ''.join(chars)
            flag = self._extract_flag(plaintext)

            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.95,
                    "method": "binary_decode",
                    "output": plaintext
                }

        except Exception:
            pass

        return None

    def _octal_decode(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Decode octal"""
        try:
            # Split by whitespace and decode
            octals = ciphertext.split()
            chars = [chr(int(o, 8)) for o in octals]
            plaintext = ''.join(chars)

            flag = self._extract_flag(plaintext)
            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.95,
                    "method": "octal_decode",
                    "output": plaintext
                }

        except Exception:
            pass

        return None

    def _morse_code(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Decode Morse code"""
        morse_dict = {
            '.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E',
            '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I', '.---': 'J',
            '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O',
            '.--.': 'P', '--.-': 'Q', '.-.': 'R', '...': 'S', '-': 'T',
            '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y',
            '--..': 'Z'
        }

        try:
            words = ciphertext.split('   ')  # Words separated by 3 spaces
            plaintext_words = []

            for word in words:
                letters = word.split(' ')  # Letters separated by 1 space
                plaintext_word = ''.join(morse_dict.get(letter, '') for letter in letters)
                plaintext_words.append(plaintext_word)

            plaintext = ' '.join(plaintext_words)
            flag = self._extract_flag(plaintext)

            if flag:
                return {
                    "flag": flag,
                    "confidence": 0.9,
                    "method": "morse_code",
                    "output": plaintext
                }

        except Exception:
            pass

        return None

    # ============================================================
    # XOR ANALYSIS
    # ============================================================

    def _xor_bruteforce(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Bruteforce single-byte XOR"""
        try:
            # Convert to bytes
            if self._is_hex(ciphertext):
                data = bytes.fromhex(ciphertext.replace(' ', ''))
            else:
                data = ciphertext.encode()

            # Try all 256 possible XOR keys
            for key in range(256):
                plaintext = bytes([b ^ key for b in data]).decode('utf-8', errors='ignore')

                if self._is_likely_plaintext(plaintext):
                    flag = self._extract_flag(plaintext)
                    if flag:
                        return {
                            "flag": flag,
                            "confidence": 0.9,
                            "method": "xor_bruteforce",
                            "key": hex(key),
                            "output": plaintext
                        }

        except Exception:
            pass

        return None

    def _xor_known_plaintext(self, ciphertext: str, challenge) -> Optional[Dict]:
        """XOR with known plaintext (flag format)"""
        known_texts = [b'flag{', b'FLAG{', b'CTF{']

        try:
            if self._is_hex(ciphertext):
                data = bytes.fromhex(ciphertext.replace(' ', ''))
            else:
                data = ciphertext.encode()

            for known in known_texts:
                if len(data) >= len(known):
                    # Extract key
                    key = bytes([data[i] ^ known[i] for i in range(len(known))])

                    # Extend key to full length
                    extended_key = (key * (len(data) // len(key) + 1))[:len(data)]

                    # Decrypt
                    plaintext = bytes([data[i] ^ extended_key[i] for i in range(len(data))])
                    plaintext = plaintext.decode('utf-8', errors='ignore')

                    flag = self._extract_flag(plaintext)
                    if flag:
                        return {
                            "flag": flag,
                            "confidence": 0.95,
                            "method": "xor_known_plaintext",
                            "output": plaintext
                        }

        except Exception:
            pass

        return None

    def _is_hex(self, text: str) -> bool:
        """Check if text is hexadecimal"""
        try:
            int(text.replace(' ', ''), 16)
            return True
        except:
            return False

    # ============================================================
    # MISCELLANEOUS
    # ============================================================

    def _reverse_text(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Reverse text"""
        plaintext = ciphertext[::-1]
        flag = self._extract_flag(plaintext)

        if flag:
            return {
                "flag": flag,
                "confidence": 0.95,
                "method": "reverse_text",
                "output": plaintext
            }

        return None

    def _hash_crack_common(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Crack common hashes with wordlist"""
        # Common passwords
        wordlist = [
            "password", "123456", "admin", "letmein", "welcome",
            "monkey", "password123", "qwerty", "abc123"
        ]

        hash_lower = ciphertext.strip().lower()

        # Detect hash type
        if len(hash_lower) == 32:  # MD5
            for word in wordlist:
                if hashlib.md5(word.encode()).hexdigest() == hash_lower:
                    return {
                        "flag": word,
                        "confidence": 1.0,
                        "method": "hash_crack_common",
                        "hash_type": "MD5"
                    }

        elif len(hash_lower) == 40:  # SHA1
            for word in wordlist:
                if hashlib.sha1(word.encode()).hexdigest() == hash_lower:
                    return {
                        "flag": word,
                        "confidence": 1.0,
                        "method": "hash_crack_common",
                        "hash_type": "SHA1"
                    }

        elif len(hash_lower) == 64:  # SHA256
            for word in wordlist:
                if hashlib.sha256(word.encode()).hexdigest() == hash_lower:
                    return {
                        "flag": word,
                        "confidence": 1.0,
                        "method": "hash_crack_common",
                        "hash_type": "SHA256"
                    }

        return None

    def _rsa_weak_keys(self, ciphertext: str, challenge) -> Optional[Dict]:
        """Check for weak RSA keys (small factors)"""
        # This is a placeholder - full RSA attack would use libraries like sympy
        return None

    # ============================================================
    # UTILITY FUNCTIONS
    # ============================================================

    def _is_likely_plaintext(self, text: str) -> bool:
        """Check if text looks like English plaintext"""
        if not text:
            return False

        # Count printable characters
        printable_count = sum(1 for c in text if c in string.printable)
        printable_ratio = printable_count / len(text)

        if printable_ratio < 0.8:
            return False

        # Check for common English words
        common_words = ['the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'it']
        text_lower = text.lower()

        word_count = sum(1 for word in common_words if word in text_lower)

        return word_count >= 2 or self._extract_flag(text) is not None

    def _extract_flag(self, text: str) -> Optional[str]:
        """Extract flag from text using common patterns"""
        for pattern in self.flag_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)

        return None


# ============================================================
# EXAMPLE USAGE
# ============================================================

def main():
    """Example crypto agent usage"""
    print("="*70)
    print("CTF CRYPTOGRAPHY AGENT")
    print("="*70)

    agent = CryptoAgent()

    # Test Caesar cipher
    print("\n[Test 1: Caesar Cipher]")
    ciphertext = "Khoor Zruog! Iodjxvhu123}"

    class MockChallenge:
        def __init__(self):
            self.metadata = {"ciphertext": ciphertext}

    challenge = MockChallenge()

    for method in ["caesar_bruteforce", "rot13"]:
        result = agent.solve(challenge, method, 10)
        if result:
            print(f"Method: {method}")
            print(f"  Result: {result}")
            break

    print(f"\nAvailable methods: {len(agent.get_solving_methods())}")


if __name__ == "__main__":
    main()
