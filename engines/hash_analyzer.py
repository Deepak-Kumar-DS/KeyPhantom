"""
KeyPhantom - Hash Analyzer

Identifies common hash formats using their structure.
This module does not crack passwords or hashes.
"""


import re


class HashAnalyzer:

    def __init__(self):
        self.patterns = {
            "bcrypt": r"^\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}$",
            "argon2": r"^\$argon2(id|i|d)\$",
            "scrypt": r"^\$scrypt\$",
            "md5_crypt": r"^\$1\$",
            "sha256_crypt": r"^\$5\$",
            "sha512_crypt": r"^\$6\$",
        }

    def analyze(self, hash_value):

        if not isinstance(hash_value, str):
            raise TypeError("Hash must be a string.")

        value = hash_value.strip()

        if not value:
            return {
                "input": value,
                "length": 0,
                "format": "Unknown",
                "candidates": [],
                "confidence": "None",
                "note": "No hash provided."
            }

        # Check structured password hash formats.
        for name, pattern in self.patterns.items():

            if re.match(pattern, value, re.IGNORECASE):

                return {
                    "input": value,
                    "length": len(value),
                    "format": name.upper(),
                    "candidates": [name.upper()],
                    "confidence": "High",
                    "note": "Recognized structured hash format."
                }

        # Check hexadecimal hashes.
        if re.fullmatch(r"[a-fA-F0-9]+", value):

            length_candidates = {
                32: ["MD5", "NTLM"],
                40: ["SHA-1"],
                56: ["SHA-224"],
                64: ["SHA-256", "SHA3-256"],
                96: ["SHA-384"],
                128: ["SHA-512", "SHA3-512"],
            }

            candidates = length_candidates.get(len(value), [])

            if candidates:

                return {
                    "input": value,
                    "length": len(value),
                    "format": "Hexadecimal Hash",
                    "candidates": candidates,
                    "confidence": "Possible",
                    "note": (
                        "Hash identification is based on length only. "
                        "Multiple algorithms may produce the same length."
                    )
                }

        return {
            "input": value,
            "length": len(value),
            "format": "Unknown",
            "candidates": [],
            "confidence": "Low",
            "note": "No supported hash format was recognized."
        }
